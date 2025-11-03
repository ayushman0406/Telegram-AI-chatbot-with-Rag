import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai
from dotenv import load_dotenv
import PyPDF2
from typing import List
import re
from collections import Counter

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")
API_KEY = os.getenv("GEMINI_API_KEY")
PDF_PATH = os.getenv("PDF_PATH", "document.pdf")
MAX_MESSAGE_LENGTH = 4000  # Telegram's limit is 4096, leaving some margin

# Configure the generative model
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

class RAGSystem:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.chunks = []
        self.load_and_process_pdf()
    
    def load_and_process_pdf(self):
        """Load PDF and split into chunks"""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                full_text = ""
                
                for page in pdf_reader.pages:
                    full_text += page.extract_text() + "\n"
                
                # Split text into chunks (approximately 300 words each for better context)
                words = full_text.split()
                chunk_size = 300
                overlap = 50  # Overlap between chunks for better context
                
                for i in range(0, len(words), chunk_size - overlap):
                    chunk = ' '.join(words[i:i + chunk_size])
                    if chunk.strip():
                        self.chunks.append(chunk)
                
                print(f"RAG system initialized with {len(self.chunks)} chunks from PDF")
        
        except FileNotFoundError:
            print(f"Warning: PDF file not found at {self.pdf_path}")
            print("Bot will work without RAG functionality")
        except Exception as e:
            print(f"Error loading PDF: {str(e)}")
    
    def preprocess_text(self, text: str) -> List[str]:
        """Convert text to lowercase and extract keywords"""
        # Remove special characters and convert to lowercase
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        # Remove extra whitespace and split into words
        words = text.split()
        # Filter out very short words (less than 3 characters)
        keywords = [word for word in words if len(word) >= 3]
        return keywords
    
    def calculate_relevance_score(self, chunk: str, query_keywords: List[str]) -> float:
        """Calculate relevance score using keyword matching"""
        chunk_keywords = self.preprocess_text(chunk)
        chunk_counter = Counter(chunk_keywords)
        
        score = 0
        for keyword in query_keywords:
            # Exact match
            score += chunk_counter.get(keyword, 0) * 2
            # Partial match (substring)
            for chunk_word in chunk_keywords:
                if keyword in chunk_word or chunk_word in keyword:
                    score += 0.5
        
        return score
    
    def get_relevant_chunks(self, query: str, top_k: int = 2) -> List[str]:
        """Retrieve most relevant chunks for a query using keyword matching"""
        if not self.chunks:
            return []
        
        try:
            query_keywords = self.preprocess_text(query)
            
            if not query_keywords:
                return []
            
            # Calculate relevance scores for all chunks
            chunk_scores = []
            for i, chunk in enumerate(self.chunks):
                score = self.calculate_relevance_score(chunk, query_keywords)
                chunk_scores.append((i, score))
            
            # Sort by score and get top-k
            chunk_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Only return chunks with non-zero scores
            relevant_chunks = []
            for idx, score in chunk_scores[:top_k]:
                if score > 0:
                    relevant_chunks.append(self.chunks[idx])
            
            return relevant_chunks
        
        except Exception as e:
            print(f"Error retrieving chunks: {str(e)}")
            return []

# Initialize RAG system
rag_system = RAGSystem(PDF_PATH)

def split_message(text: str, max_length: int = MAX_MESSAGE_LENGTH) -> List[str]:
    """Split long messages into smaller chunks"""
    if len(text) <= max_length:
        return [text]
    
    messages = []
    current_message = ""
    
    # Split by paragraphs first
    paragraphs = text.split('\n\n')
    
    for para in paragraphs:
        if len(current_message) + len(para) + 2 <= max_length:
            current_message += para + "\n\n"
        else:
            if current_message:
                messages.append(current_message.strip())
            
            # If a single paragraph is too long, split by sentences
            if len(para) > max_length:
                sentences = para.split('. ')
                for sentence in sentences:
                    if len(current_message) + len(sentence) + 2 <= max_length:
                        current_message += sentence + ". "
                    else:
                        if current_message:
                            messages.append(current_message.strip())
                        current_message = sentence + ". "
            else:
                current_message = para + "\n\n"
    
    if current_message:
        messages.append(current_message.strip())
    
    return messages

def generate_content(query: str, use_rag: bool = True) -> str:
    try:
        if use_rag and rag_system.chunks:
            # Retrieve relevant context
            relevant_chunks = rag_system.get_relevant_chunks(query, top_k=2)
            
            if relevant_chunks:
                context = "\n\n".join(relevant_chunks)
                full_prompt = f"""Based on the following context from the document, please answer the question. 
If the answer is not in the context, say so and provide a general response.
Keep your response concise and under 3500 characters.

Context:
{context[:2000]}

Question: {query}

Answer:"""
            else:
                full_prompt = f"{query}\n\nPlease keep your response concise and under 3500 characters."
        else:
            full_prompt = f"{query}\n\nPlease keep your response concise and under 3500 characters."
        
        response = model.generate_content(full_prompt)
        return response.text if hasattr(response, 'text') else "Sorry, I couldn't generate a response."
    
    except Exception as e:
        return f"There was an error generating the response: {str(e)}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.first_name
    rag_status = "enabled ✅" if rag_system.chunks else "disabled ❌ (PDF not loaded)"
    system_message = f"""Hello {user_id}! I am a chatbot with RAG functionality.

RAG Status: {rag_status}

Commands:
/start - Show this message
/rag_on - Enable RAG (document search)
/rag_off - Disable RAG (direct chat)
/info - Show document information

How can I help you today?"""
    await update.message.reply_text(system_message)

async def rag_on(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data['use_rag'] = True
    status = "✅ RAG enabled." if rag_system.chunks else "⚠️ RAG enabled, but no document is loaded."
    await update.message.reply_text(f"{status} I'll use the document to answer your questions.")

async def rag_off(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data['use_rag'] = False
    await update.message.reply_text("✅ RAG disabled. I'll answer without referencing the document.")

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if rag_system.chunks:
        info_text = f"""📄 Document Information:
        
File: {os.path.basename(PDF_PATH)}
Chunks: {len(rag_system.chunks)}
Search Method: Keyword-based
Status: Ready ✅

The document has been processed and is available for questions."""
    else:
        info_text = f"""❌ No document loaded. 

Please ensure a PDF file is available at:
{PDF_PATH}"""
    
    await update.message.reply_text(info_text)

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text
    
    # Check if RAG is enabled (default: True)
    use_rag = context.user_data.get('use_rag', True)
    
    # Show typing indicator
    await update.message.chat.send_action(action="typing")
    
    response_text = generate_content(user_message, use_rag=use_rag)
    
    # Split message if it's too long
    messages = split_message(response_text)
    
    # Send all message parts
    for msg in messages:
        await update.message.reply_text(msg)

# Build the application
app = ApplicationBuilder().token(TOKEN).build()

# Add handlers
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("rag_on", rag_on))
app.add_handler(CommandHandler("rag_off", rag_off))
app.add_handler(CommandHandler("info", info))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

# Run the bot
print("Starting bot...")
print(f"Looking for PDF at: {PDF_PATH}")
app.run_polling()
# 🤖 Telegram RAG Chatbot

A Telegram chatbot powered by Google's Gemini AI with Retrieval-Augmented Generation (RAG) functionality. The bot can answer questions based on a PDF document or engage in general conversation.

---

## ✨ Features

- 📚 **RAG Functionality** - Search and retrieve relevant information from PDF documents
- 🔍 **Keyword-based Search** - Efficient document chunking and relevance scoring
- 🔄 **Dual Mode Operation** - Toggle between document-based and general chat modes
- ✂️ **Long Message Handling** - Automatically splits responses that exceed Telegram's character limit
- 🧩 **Context-Aware Responses** - Uses overlapping text chunks for better context retention

---

## 📋 Prerequisites

- Python 3.8 or higher
- A Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- Google Gemini API Key (from [Google AI Studio](https://makersuite.google.com/app/apikey))
- A PDF document to use as knowledge base

---

## 🚀 Installation

### 1. Clone this repository

```bash
git clone https://github.com/yourusername/telegram-rag-chatbot.git
cd telegram-rag-chatbot
```

### 2. Install required dependencies

```bash
pip install python-telegram-bot google-generativeai python-dotenv PyPDF2
```

Or using requirements.txt:

```bash
pip install -r requirements.txt
```

### 3. Create a `.env` file in the project root

```env
TELEGRAM_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
PDF_PATH=path/to/your/document.pdf
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `TELEGRAM_TOKEN` | Your Telegram bot token from BotFather | ✅ Yes |
| `GEMINI_API_KEY` | Your Google Gemini API key | ✅ Yes |
| `PDF_PATH` | Path to your PDF document | ⚠️ Optional (default: `document.pdf`) |

### RAG System Parameters

You can adjust these parameters in the code:

- `chunk_size`: Number of words per chunk (default: 300)
- `overlap`: Number of overlapping words between chunks (default: 50)
- `top_k`: Number of relevant chunks to retrieve (default: 2)

---

## 💻 Usage

### Starting the Bot

```bash
python bot.py
```

You should see:
```
Starting bot...
Looking for PDF at: document.pdf
RAG system initialized with X chunks from PDF
```

### Available Commands

| Command | Description |
|---------|-------------|
| `/start` | Display welcome message and bot status |
| `/rag_on` | Enable RAG mode (search document for answers) |
| `/rag_off` | Disable RAG mode (general conversation) |
| `/info` | Show document information and statistics |

### Interacting with the Bot

**With RAG enabled** (default):
- Ask questions about the content in your PDF
- The bot will search relevant sections and provide context-based answers

**With RAG disabled**:
- Have general conversations
- Get responses without document context

---

## 🔧 How It Works

### RAG Pipeline

```
1. Document Loading
   ↓
2. Text Chunking (300 words with 50-word overlap)
   ↓
3. User Query → Keyword Extraction
   ↓
4. Relevance Scoring (keyword matching)
   ↓
5. Top-K Chunk Retrieval
   ↓
6. Context + Query → Gemini AI
   ↓
7. Response Generation
```

### Keyword Matching Algorithm

The bot uses a simple but effective keyword-based relevance scoring:
- ✅ **Exact keyword matches** receive higher scores (2x weight)
- ⚡ **Partial matches** (substrings) receive lower scores (0.5x weight)
- 🎯 Only chunks with non-zero scores are returned

---

## 📁 Project Structure

```
telegram-rag-chatbot/
│
├── bot.py              # Main bot script
├── .env                # Environment variables (create this)
├── .env.example        # Example environment file
├── document.pdf        # Your PDF knowledge base
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 💬 Example Interactions

```
👤 User: What is covered in chapter 3?
🤖 Bot: [Searches PDF and provides answer based on chapter 3 content]

👤 User: /rag_off
🤖 Bot: ✅ RAG disabled. I'll answer without referencing the document.

👤 User: Tell me a joke
🤖 Bot: [Provides a general response without searching the document]
```

---

## ⚠️ Limitations

- 📏 Maximum message length: 4000 characters (Telegram limitation)
- 📄 PDF text extraction may not work well with scanned documents or images
- 🔍 Keyword-based search is simpler than semantic search but more efficient
- ⏱️ Gemini API rate limits apply based on your plan

---

## 🐛 Troubleshooting

### Bot doesn't start
- ✔️ Verify your Telegram token is correct in `.env`
- ✔️ Check that all dependencies are installed: `pip install -r requirements.txt`
- ✔️ Ensure Python version is 3.8+

### PDF not loading
- ✔️ Ensure the PDF path in `.env` is correct (use absolute path if needed)
- ✔️ Verify the PDF is readable and not encrypted
- ✔️ Check console output for error messages

### RAG not working
- ✔️ Check if document loaded successfully in console output
- ✔️ Use `/info` command to verify document status
- ✔️ Try `/rag_on` to ensure RAG mode is enabled

---

## 🎯 Future Enhancements

- [ ] Support for multiple document formats (DOCX, TXT, HTML)
- [ ] Semantic search using embeddings (ChromaDB, FAISS)
- [ ] Conversation history and context management
- [ ] User-specific document uploads
- [ ] Advanced filtering and search options
- [ ] Multi-language support
- [ ] Voice message support

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---



## 🙏 Credits

- Built with [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)
- Powered by [Google Gemini AI](https://ai.google.dev/)
- PDF processing via [PyPDF2](https://pypdf2.readthedocs.io/)

---


Made with ❤️ by [Your Name]

</div>

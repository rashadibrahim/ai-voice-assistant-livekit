# AI Voice Assistant with LiveKit

A sophisticated AI-powered voice assistant built with LiveKit, featuring real-time voice interaction, document retrieval, web search, note-taking, and email capabilities.

## Features

### 🎤 Voice Interaction
- Real-time voice-to-text using Groq's Whisper model
- Natural text-to-speech using Deepgram
- Voice Activity Detection (VAD) with Silero
- Background noise cancellation

### 📚 Document Retrieval
- **PDF Retrieval**: Specifically designed to query company policy documents using vector similarity search. The `PDF_PATH` can point to either a single PDF file or a directory containing multiple PDF files. *Note: To use this for other types of documents, you'll need to modify the function internals in the code.*
- **Excel Retrieval**: Specifically designed to search and retrieve stock prices for products from Excel spreadsheets. The `EXCEL_PATH` can point to either a single Excel file or a directory containing multiple Excel files. *Note: To use this for other types of data, you'll need to modify the function internals in the code.*
- Vector embeddings using HuggingFace models (all-MiniLM-L6-v2)
- FAISS vector store for efficient similarity search

### 🔍 Web Search
- Real-time web search capabilities using Tavily Search API
- Returns relevant results with titles, URLs, content, and relevance scores

### 📝 Note Management
- Create, read, update, and delete notes
- Categorize notes for better organization
- SQLite database backend with SQLAlchemy ORM
- Pagination and filtering support

### 📧 Email Integration
- Send emails directly through voice commands
- SMTP integration (Gmail compatible)

### 🕐 Time & Date
- Get current time in any timezone
- Default timezone: Africa/Cairo

## Project Structure

```
.
├── voice_agent.py           # Main LiveKit agent server
├── agent_tools.py            # Function tools for the AI assistant
├── database_setup.py         # Database models and configuration
├── db_queries.py             # Database CRUD operations
├── pdf_vector_store.py       # PDF ingestion and vector store creation
├── pdf_retrieval.py          # PDF document retrieval
├── excel_vector_store.py     # Excel ingestion and vector store creation
├── excel_retrieval.py        # Excel data retrieval
├── websearch.py              # Web search functionality
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Prerequisites

- Python 3.10 or higher
- LiveKit account and credentials
- API keys for:
  - Groq (for STT)
  - Deepgram (for TTS)
  - Tavily (for web search)
  - Google Generative AI (optional)

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd <repo-name>
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys and configuration:
   - `GROQ_API_KEY`: Your Groq API key
   - `DEEPGRAM_API_KEY`: Your Deepgram API key
   - `TAVILY_API_KEY`: Your Tavily API key
   - `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`: LiveKit credentials
   # the below variables if not present the code will still works however the corresponding tools will not be added
   - `PDF_PATH`: Path to PDF files directory (optional)
   - `EXCEL_PATH`: Path to Excel files directory (optional)
   - `MAIL_ACCOUNT`, `MAIL_PASSWORD`: Email credentials (optional)
   - `DATABASE_URL`: Database connection string (optional)

5. **Initialize the database (optional will be done automatically if the DATABASE_URL var is added)**
   ```bash
   python database_setup.py
   ```

6. **Prepare data sources (optional)**
   
   If you want to use PDF or Excel retrieval:
   - **PDF_PATH**: Can be set to either a single PDF file path or a directory containing multiple PDF files
   - **EXCEL_PATH**: Can be set to either a single Excel file path or a directory containing multiple Excel files
   - The vector stores will be created automatically on first run
   
   **Important**: The PDF retrieval is designed for company policy documents, and Excel retrieval is designed for stock price data. To use these features for different purposes, you'll need to modify the corresponding function implementations in the code.

## Usage

### Running the Voice Agent

Start the LiveKit agent server:

```bash
python voice_agent.py start
```

The agent will:
- Connect to your LiveKit room
- Initialize all available tools based on your environment configuration
- Greet users and offer assistance
- Respond to voice commands using the configured tools

**Console Mode:**
You can also run the agent in console mode for testing and development:
```bash
python voice_agent.py console
```
In console mode, you can switch to text mode to provide inputs. This is particularly useful for invoking the email function where you can type the recipient, subject, and body directly.

### Available Voice Commands

Users can interact with the assistant using natural language:

- **Time queries**: "What time is it?" / "What's the current date?"
- **Web search**: "Search for the latest AI news"
- **Note management**: 
  - "Create a note: Meeting at 3 PM"
  - "List all my notes"
  - "Update note 5 with new text"
  - "Delete note 3"
- **Document queries**: 
  - "What's the company policy on working hours?"
  - "Check stock levels for laptops"
- **Email**: "Send an email to john@example.com about the meeting"

### Programmatic Usage

You can also use individual components programmatically:

**PDF Retrieval:**
```python
from pdf_retrieval import retrieve_from_pdf

results = retrieve_from_pdf("company vacation policy", top_k=3)
for result in results:
    print(f"Source: {result['source']}, Page: {result['page']}")
    print(result['content'])
```

**Excel Retrieval:**
```python
from excel_retrieval import retrieve_from_excel

results = retrieve_from_excel("laptop stock", top_k=3)
for result in results:
    print(f"Source: {result['source']}, Row: {result['row']}")
    print(result['content'])
```

**Database Operations:**
```python
from db_queries import add_note, list_notes

# Add a note
note = add_note("Important meeting tomorrow", category="work")

# List notes
notes = list_notes(limit=10, category="work")
```

## Configuration

### Agent Instructions

You can customize the agent's behavior by editing the `instructions` in [voice_agent.py](voice_agent.py):

```python
instructions="""
You are a helpful voice AI assistant.
You can assist users with a variety of tasks using the available tools.
Always use the tools when appropriate.
Be polite and concise in your responses.
"""
```

### Models

The project uses the following models (configurable in [voice_agent.py](voice_agent.py)):
- **STT**: Groq Whisper Large V3
- **LLM**: Groq Qwen3-32B
- **TTS**: Deepgram Aura Asteria EN
- **VAD**: Silero VAD

## Development

### Adding New Tools

To add new function tools:

1. Define the tool in [agent_tools.py](agent_tools.py):
   ```python
   @function_tool()
   async def my_new_tool(context: RunContext, param: str) -> str:
       """Tool description."""
       # Implementation
       return result
   ```

2. Add it to the `get_tools()` function:
   ```python
   def get_tools():
       tools = [get_current_time, web_search, my_new_tool]
       # ... rest of the code
   ```

### Database Schema

The notes table schema:
- `id`: Primary key
- `note_text`: Note content (required)
- `category`: Optional category for organization
- `created_at`: Timestamp with index

## Troubleshooting

**Vector store not found error:**
- Ensure `PDF_PATH` or `EXCEL_PATH` is set correctly in `.env`
- Check that the directories contain the expected file types
- The vector stores are created automatically on first run

**Email sending fails:**
- For Gmail, use an App Password instead of your regular password
- Enable 2-factor authentication and generate an App Password
- Ensure SMTP settings are correct

**LiveKit connection issues:**
- Verify your LiveKit credentials in `.env`
- Check that your LiveKit server is accessible
- Ensure firewall allows WebRTC connections

## License

This project is provided as-is for educational and development purposes.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- [LiveKit](https://livekit.io/) for real-time voice infrastructure
- [Groq](https://groq.com/) for fast LLM inference
- [Deepgram](https://deepgram.com/) for text-to-speech
- [LangChain](https://langchain.com/) for document processing
- [Tavily](https://tavily.com/) for web search capabilities

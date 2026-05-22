# AI PDF Q&A SaaS

A complete RAG-based PDF question-answering system built with FastAPI, PostgreSQL, and Groq API. This project demonstrates modern AI infrastructure including vector databases, embeddings, and retrieval-augmented generation.

## Features

- **PDF Upload & Processing**: Upload PDF files with automatic text extraction and intelligent chunking
- **Vector Embeddings**: Generate embeddings using sentence-transformers and store in PostgreSQL with pgvector
- **RAG Pipeline**: Retrieve relevant document chunks and generate AI-powered answers
- **Chat Interface**: Conversational Q&A with citation retrieval
- **Document Summarization**: Generate short, medium, or long summaries using map-reduce approach
- **Scalable Architecture**: Docker-based deployment with PostgreSQL, Redis, and FastAPI

## Tech Stack

**Backend**
- FastAPI - Modern Python web framework
- PostgreSQL + pgvector - Relational database with vector support
- Redis - Caching layer (optional)
- SQLAlchemy - ORM for database operations

**AI/ML**
- LangChain - Orchestration framework with PromptTemplate and LLM abstractions
- LangChain OpenAI - OpenAI-compatible LLM integration for Groq API
- Groq API - Free LLM hosting (Llama 3, Mixtral)
- sentence-transformers - Local embeddings (all-MiniLM-L6-v2)
- pdfplumber - PDF text extraction

**Frontend**
- Streamlit - Simple Python-based UI

**DevOps**
- Docker & Docker Compose - Containerization
- GitHub Actions - CI/CD (optional)

## Prerequisites

- Python 3.10+
- Docker and Docker Compose
- Groq API key (free at https://groq.com/)
- (Optional) Hugging Face API key

## Setup Instructions

### 1. Clone the Repository

```bash
cd "AI PDF QnA SaaS"
```

### 2. Get API Keys

**Groq API (Required)**
1. Sign up at https://console.groq.com/
2. Get your API key from the dashboard
3. It's free with generous limits

**Hugging Face (Optional)**
- Not required for local embeddings, but can be used for other models

### 3. Configure Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Start Services with Docker Compose

```bash
docker-compose up -d
```

This will start:
- PostgreSQL with pgvector (port 5432)
- Redis (port 6379)
- FastAPI backend (port 8000)
- Streamlit frontend (port 8501)

### 5. Access the Application

- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Frontend**: http://localhost:8501

## Local Development (Without Docker)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start PostgreSQL

Using Docker:
```bash
docker run -d \
  --name pdf_qa_postgres \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=pdf_qa_db \
  -p 5432:5432 \
  pgvector/pgvector:pg16
```

### 3. Start Redis (Optional)

```bash
docker run -d --name pdf_qa_redis -p 6379:6379 redis:7-alpine
```

### 4. Configure Environment

Set environment variables or create `.env` file:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/pdf_qa_db
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the Application

**Backend**:
```bash
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend** (in a new terminal):
```bash
streamlit run frontend/streamlit_app.py
```

## API Endpoints

### Documents
- `POST /api/v1/upload` - Upload a PDF file
- `GET /api/v1/documents` - List all documents
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete a document
- `GET /api/v1/documents/{id}/chunks` - Get document chunks
- `POST /api/v1/documents/{id}/summarize` - Summarize document

### Chat
- `POST /api/v1/chat` - Send a message and get AI response
- `POST /api/v1/sessions` - Create a new chat session
- `GET /api/v1/sessions` - List all sessions
- `GET /api/v1/sessions/{id}` - Get session details
- `GET /api/v1/sessions/{id}/messages` - Get session messages

## Usage Example

### Using the Frontend

1. Open http://localhost:8501
2. Upload a PDF file from the sidebar
3. Wait for processing (status will show "completed")
4. Ask questions in the chat interface
5. View citations for each answer
6. Generate summaries of different lengths

### Using the API

```bash
# Upload a PDF
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@document.pdf"

# Get document ID from response, then create a session
curl -X POST "http://localhost:8000/api/v1/sessions" \
  -H "Content-Type: application/json" \
  -d '{"document_id": "YOUR_DOCUMENT_ID"}'

# Send a chat message
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "YOUR_SESSION_ID", "message": "What is this document about?"}'
```

## Project Structure

```
ai-pdf-qa-saas/
├── app/
│   ├── api/
│   │   ├── routes/          # API endpoints
│   │   └── main.py          # FastAPI app
│   ├── core/
│   │   ├── config.py        # Configuration
│   │   └── database.py      # Database connection
│   ├── models/
│   │   ├── database.py      # SQLAlchemy models
│   │   └── schemas.py       # Pydantic schemas
│   ├── services/
│   │   ├── pdf_processor.py # PDF text extraction
│   │   ├── chunker.py       # Text chunking
│   │   ├── embeddings.py    # Embedding generation
│   │   ├── vector_store.py  # Vector operations
│   │   ├── rag_pipeline.py  # RAG orchestration
│   │   └── summarizer.py    # Document summarization
│   └── utils/
│       └── helpers.py       # Utility functions
├── frontend/
│   └── streamlit_app.py     # Streamlit UI
├── tests/
│   ├── test_chunker.py      # Chunker tests
│   └── test_api.py          # API tests
├── docker-compose.yml       # Docker orchestration
├── Dockerfile               # Docker image
├── requirements.txt         # Python dependencies
└── .env.example             # Environment template
```

## Running Tests

```bash
pytest tests/
```

## Learning Outcomes

This project teaches you:

**Backend Development**
- RESTful API design with FastAPI
- Database modeling with PostgreSQL and SQLAlchemy
- Async programming patterns
- Error handling and validation

**AI Infrastructure**
- Embedding generation and vector search
- RAG pipeline architecture
- Prompt engineering
- LLM API integration

**Retrieval Systems**
- Vector database operations (pgvector)
- Similarity search algorithms
- Chunking strategies
- Citation and relevance scoring

**API Architecture**
- Authentication concepts
- Rate limiting
- Streaming responses
- Session management

**DevOps**
- Docker containerization
- CI/CD pipelines
- Environment management
- Deployment strategies

## Deployment Options

### Free Tier Deployment

**Render** (recommended)
1. Deploy PostgreSQL with pgvector
2. Deploy FastAPI backend
3. Deploy Streamlit frontend

**Railway**
- Similar to Render, supports PostgreSQL and Docker

**Vercel**
- For frontend deployment
- Use external PostgreSQL service

### GitHub Deployment

Use GitHub Actions for CI/CD:
- Run tests on push
- Build Docker images
- Deploy to cloud platforms

## Troubleshooting

**Database connection errors**
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify pgvector extension is installed

**Embedding errors**
- Ensure sentence-transformers is installed
- Check HUGGINGFACE_API_KEY if using remote models

**Groq API errors**
- Verify GROQ_API_KEY is set
- Check API quota limits
- Ensure network connectivity

**PDF processing errors**
- Verify PDF file is not corrupted
- Check file size limits (default 10MB)
- Ensure pdfplumber is installed

## Contributing

This is a learning project. Feel free to:
- Add new features
- Improve existing code
- Add more tests
- Enhance documentation

## License

MIT License - feel free to use this project for learning and development.

## Acknowledgments

- Groq for free LLM API access
- Hugging Face for sentence-transformers
- LangChain for RAG framework
- FastAPI for the excellent web framework

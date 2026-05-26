# RAG Backend API

A production-ready Retrieval-Augmented Generation (RAG) backend built with FastAPI. Supports document ingestion, semantic search, multi-turn conversations, and interview booking via LLM.

---

## Features

- **Document Ingestion** — Upload `.pdf` or `.txt` files with two chunking strategies
- **Semantic Search** — Embeddings stored and queried via Qdrant vector database
- **Conversational RAG** — Multi-turn chat with Redis-backed memory per session
- **Interview Booking** — Natural language booking extraction via Groq LLM
- **SQL Metadata Storage** — Document and booking records persisted in SQLite

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| LLM | Groq (llama-3.3-70b-versatile) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector DB | Qdrant |
| Chat Memory | Redis |
| SQL Database | SQLite + SQLAlchemy |
| PDF Parsing | pdfplumber |

---

## Project Structure

```
rag-project/
├── app/
│   ├── main.py                         # FastAPI app entry point
│   ├── core/
│   │   └── config.py                   # Environment settings
│   ├── db/
│   │   ├── models.py                   # SQLAlchemy models
│   │   └── session.py                  # DB engine and session
│   ├── schemas/
│   │   ├── booking.py                  # Booking Pydantic schemas
│   │   ├── ingestion.py                # Ingestion Pydantic schemas
│   │   └── rag.py                      # Chat Pydantic schemas
│   ├── services/
│   │   ├── chunking/
│   │   │   ├── fixed_chunk.py          # Fixed-size chunking strategy
│   │   │   └── semantic_chunk.py       # Embedding-based semantic chunking
│   │   ├── embeddings/
│   │   │   └── embedding_service.py    # Sentence-transformer embeddings
│   │   ├── memory/
│   │   │   └── redis_memory.py         # Redis chat history
│   │   ├── rag/
│   │   │   ├── booking_agent.py        # LLM booking extraction
│   │   │   ├── booking_service.py      # Booking DB operations
│   │   │   ├── generator.py            # LLM response generation
│   │   │   └── retriever.py            # Qdrant context retrieval
│   │   └── vector_store/
│   │       └── qdrant_service.py       # Qdrant collection management
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   │           ├── booking.py          # GET /bookings endpoints
│   │           ├── ingestion.py        # POST /ingest endpoint
│   │           └── rag.py              # POST /chat endpoint
│   └── utils/
│       └── pdf_loader.py               # PDF text extraction
├── .env                                # Environment variables (not committed)
├── .env.example                        # Environment variable template
├── .gitignore                          # Git ignore rules
├── docker-compose.yml                  # Qdrant + Redis services
├── requirements.txt                    # Python dependencies
└── README.md
```

---

## Prerequisites

- Python 3.10+
- Docker Desktop (for Qdrant and Redis)
- Groq API key — free at https://console.groq.com/keys

---

## Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/rag-project.git
cd rag-project
```

### 2. Create and activate virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example env file and fill in your values:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and set your Groq API key:

```
GROQ_API_KEY=gsk_your_key_here
```

### 5. Start Qdrant and Redis

```bash
docker-compose up -d
```

### 6. Run the server

```bash
uvicorn app.main:app --reload
```

The API will be available at **http://127.0.0.1:8000**

Interactive docs at **http://127.0.0.1:8000/docs**

---

## API Reference

### Document Ingestion

#### `POST /api/v1/ingest`

Upload a `.pdf` or `.txt` file to extract, chunk, embed, and store.

**Parameters:**
| Name | Type | Required | Description |
|---|---|---|---|
| file | file | Yes | `.pdf` or `.txt` file |
| chunk_strategy | string | No | `fixed` (default) or `semantic` |

**Example request (curl):**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/ingest \
  -F "file=@document.pdf" \
  -F "chunk_strategy=fixed"
```

**Example response:**
```json
{
  "filename": "document.pdf",
  "chunk_strategy": "fixed",
  "total_chunks": 12,
  "created_at": "2024-06-15T10:00:00"
}
```

---

### Conversational RAG

#### `POST /api/v1/chat`

Ask a question. Automatically detects booking intent and handles it separately.

**Request body:**
```json
{
  "session_id": "user123",
  "question": "What is machine learning?"
}
```

**Example response:**
```json
{
  "answer": "Machine learning is a subset of artificial intelligence..."
}
```

**Multi-turn example** — follow up in the same session:
```json
{
  "session_id": "user123",
  "question": "Can you give me an example?"
}
```

**Booking example:**
```json
{
  "session_id": "user123",
  "question": "Book an interview for John Doe, john@example.com, on 2024-06-15 at 10:00"
}
```

Response:
```json
{
  "answer": "Interview booked successfully!\n\nName:  John Doe\nEmail: john@example.com\nDate:  2024-06-15\nTime:  10:00"
}
```

---

### Bookings

#### `GET /api/v1/bookings`

Retrieve all interview bookings.

**Example response:**
```json
[
  {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "interview_date": "2024-06-15",
    "interview_time": "10:00",
    "created_at": "2024-06-15T10:00:00"
  }
]
```

#### `GET /api/v1/bookings/{booking_id}`

Retrieve a single booking by ID.

---

## Chunking Strategies

| Strategy | Description |
|---|---|
| `fixed` | Splits text into chunks of 500 characters with 50-character overlap |
| `semantic` | Groups sentences by embedding cosine similarity (threshold: 0.75) |

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | — | **Required.** Groq API key |
| `QDRANT_HOST` | `localhost` | Qdrant host |
| `QDRANT_PORT` | `6333` | Qdrant port |
| `REDIS_HOST` | `localhost` | Redis host |
| `REDIS_PORT` | `6379` | Redis port |

---

## Running with Docker

If you want to run the full stack including the API in Docker, you can extend `docker-compose.yml`. For now, Qdrant and Redis run in Docker while the API runs locally.

Start dependencies:
```bash
docker-compose up -d
```

Stop dependencies:
```bash
docker-compose down
```

---

## Notes

- The SQLite database file `rag.db` is created automatically on first run
- Chat history is stored in Redis per `session_id` — different session IDs are fully isolated
- Qdrant collection `documents` is created automatically on startup if it doesn't exist
- If you change DB models, delete `rag.db` and restart to recreate the schema
# Palm Mind AI - RAG Backend

A modular Retrieval-Augmented Generation (RAG) backend built with **FastAPI**, **Groq**, **Qdrant**, and **Upstash Redis**.

This project provides document ingestion, document-based question answering, conversational memory, and interview booking functionality through REST APIs.

## Features

### 1. Document Ingestion API

- Upload PDF and TXT documents.
- Extract text from uploaded documents.
- Support two selectable chunking strategies:
  - Fixed-size chunking
  - Paragraph-based chunking
- Generate text embeddings using Sentence Transformers.
- Store embeddings and document chunks in Qdrant Cloud.
- Store document metadata in SQLite using SQLAlchemy.

### 2. Conversational RAG API

- Custom RAG implementation without `RetrievalQAChain`.
- Retrieve relevant document chunks using vector similarity search.
- Generate context-aware responses using Groq.
- Maintain multi-turn conversation history using Upstash Redis.
- Support document-specific and general document queries.
- Return source information with generated answers.

### 3. Interview Booking

- Conversational collection of candidate information.
- Validate candidate name, email, interview date, and time.
- Maintain temporary booking information in Redis.
- Request explicit confirmation before creating a booking.
- Store confirmed interview bookings in SQLite.
- Prevent duplicate bookings and occupied time slots.

## Technology Stack

| Component | Technology |
|---|---|
| Backend framework | FastAPI |
| Programming language | Python |
| LLM provider | Groq |
| Embedding model | Sentence Transformers |
| Vector database | Qdrant Cloud |
| Conversation memory | Upstash Redis |
| Relational database | SQLite |
| ORM | SQLAlchemy |
| Data validation | Pydantic |
| API documentation | Swagger UI |

## Architecture

```text
                 Client
                   |
                   v
              FastAPI
                   |
          +--------+--------+
          |                 |
          v                 v
   Document Ingestion   Conversational Chat
          |                 |
          v                 v
    Text Extraction    Booking Detection
          |                 |
          v                 v
      Chunking          Booking Flow
          |                 |
          v                 v
     Embeddings       Redis Draft Memory
          |                 |
          v                 v
       Qdrant          User Confirmation
          |                 |
          v                 v
    SQL Metadata      SQLite Bookings

          Conversational RAG
                  |
                  v
             Qdrant Search
                  |
                  v
           Retrieved Context
                  |
                  v
                Groq
                  |
                  v
             Final Answer
                  |
                  v
             Redis Memory
```

## Project Structure

```text
palm-rag-api/
│
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── documents.py
│   │       ├── chat.py
│   │       └── bookings.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── db/
│   │   ├── models.py
│   │   └── session.py
│   │
│   ├── schemas/
│   │   ├── booking.py
│   │   └── chat.py
│   │
│   ├── services/
│   │   ├── extractor.py
│   │   ├── chunker.py
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   ├── file_storage.py
│   │   ├── retriever.py
│   │   ├── llm.py
│   │   ├── conversation_memory.py
│   │   ├── booking_flow.py
│   │   └── booking_service.py
│   │
│   └── main.py
│
├── tests/
│   ├── test_chunker.py
│   ├── test_booking_flow.py
│   └── test_booking_memory.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or newer
- Groq API key
- Qdrant Cloud account and API key
- Upstash Redis database and REST credentials

### 1. Clone the repository

```bash
git clone https://github.com/DineshKarki10/palm-rag-api
cd palm-rag-api
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the following values:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model

QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key

UPSTASH_REDIS_REST_URL=your_upstash_redis_url
UPSTASH_REDIS_REST_TOKEN=your_upstash_redis_token

DATABASE_URL=sqlite:///./app.db

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

Use the exact variable names defined in `app/core/config.py` if they differ from these examples.

**Never commit your actual `.env` file or API credentials.**

### 5. Start the application

```powershell
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 6. Explore API documentation

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/documents/upload` | Upload and process documents |
| POST | `/api/v1/chat` | Conversational RAG and booking |
| POST | `/api/v1/bookings/confirm` | Direct booking confirmation |

## Testing

Run the test suite:

```powershell
pytest tests/ -v
```

## Design Decisions

- **Custom RAG:** Retrieval, context construction, and LLM generation are implemented directly without using `RetrievalQAChain`.
- **Qdrant:** Stores vector embeddings and associated chunk metadata.
- **Redis:** Maintains conversation history and temporary booking drafts.
- **SQLite:** Stores persistent document metadata and confirmed interview bookings.
- **Explicit confirmation:** A booking is not saved until the candidate confirms the collected information.
- **Modular architecture:** API routes, schemas, database models, and business logic are separated into dedicated modules.

## Author
Dinesh Karki
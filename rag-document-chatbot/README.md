# 🤖 RAG Document Chatbot

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python"/>
  <img src="https://img.shields.io/badge/FastAPI-0.111-green?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/ChromaDB-Vector%20Store-red?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-gray?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/status-production-brightgreen?style=for-the-badge"/>
</p>

> **Production-grade Retrieval-Augmented Generation (RAG) chatbot that answers natural language questions over large document corpora. Runs fully on-premise with Ollama — no data leaves your network. Built for a utility company (SSGC) to make 500+ internal policy documents instantly searchable.**

---

## What It Does

- Ingests PDF, DOCX, and TXT files into a persistent ChromaDB vector store
- Answers questions using context retrieved from YOUR documents (not hallucinated)
- Returns answers with source citations: document name + page number
- Streams responses token-by-token for low-latency UX
- Supports multiple collections (e.g., one per department or project)

---

## Architecture

```
User Query
    |
    v
[FastAPI REST API]
    |
    v
[Ollama Embedder]          nomic-embed-text model
    | (query vector)
    v
[ChromaDB]                 cosine similarity, top-k=5
    | (relevant chunks + metadata)
    v
[Context Builder]          assembles chunks with source refs
    |
    v
[Ollama LLM]               llama3.1:8b, streaming
    |
    v
{answer, sources: [{doc, page, score}]}
```

---

## Project Structure

```
rag-document-chatbot/
├── app/
│   ├── main.py         # FastAPI app — /chat, /collections, /ingest
│   ├── config.py       # Settings via environment variables
│   ├── models.py       # Request/response Pydantic schemas
│   ├── embedder.py     # Ollama embedding client
│   ├── retriever.py    # ChromaDB query + storage logic
│   └── llm_client.py  # Ollama LLM client (sync + streaming)
├── ingestion/
│   ├── ingest.py       # CLI: python ingestion/ingest.py --collection X --path ./data/
│   ├── chunker.py      # Sliding window text chunker with overlap
│   └── loaders.py      # PDF (PyMuPDF), DOCX, TXT loaders
├── data/               # Drop documents here for ingestion
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## Setup

### Prerequisites

- Python 3.11+
- [Ollama](https://ollama.ai) running locally

```bash
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

### Install

```bash
git clone https://github.com/fuzailraza/rag-document-chatbot.git
cd rag-document-chatbot
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### Ingest Documents

```bash
# Drop PDFs/DOCX/TXT files into data/ then:
python ingestion/ingest.py --collection my_docs --path ./data/

# Output:
# Processing: policy_manual.pdf
#   -> 143 chunks ingested
# Processing: procedures.docx
#   -> 67 chunks ingested
# Ingestion complete. Total chunks: 210
```

### Run

```bash
uvicorn app.main:app --reload --port 8000
# Or: docker-compose up -d
```

---

## API Reference

### POST /chat

```json
{
  "query": "What is the procedure for reporting a gas leak?",
  "collection": "ssgc_policies",
  "top_k": 5,
  "stream": false
}
```

**Response:**
```json
{
  "answer": "According to the SSGC Safety Manual, in the event of a suspected gas leak...",
  "sources": [
    {"document": "safety_manual_2023.pdf", "page": 47, "relevance_score": 0.91},
    {"document": "emergency_procedures.pdf", "page": 12, "relevance_score": 0.87}
  ],
  "collection": "ssgc_policies"
}
```

### GET /collections — list all collections
### DELETE /collections/{name} — remove a collection

---

## Environment Variables

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_LLM_MODEL=llama3.1:8b
OLLAMA_EMBED_MODEL=nomic-embed-text
CHROMA_PERSIST_DIR=./chroma_db
MAX_CHUNK_SIZE=512
CHUNK_OVERLAP=64
```

---

*Built by Fuzail Raza — AI Automation Engineer*

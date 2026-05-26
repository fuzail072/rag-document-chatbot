from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.config import settings
from app.models import ChatRequest, ChatResponse, SourceReference
from app.embedder import OllamaEmbedder
from app.retriever import ChromaRetriever
from app.llm_client import OllamaLLM

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="RAG Document Chatbot", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

embedder = OllamaEmbedder()
retriever = ChromaRetriever()
llm = OllamaLLM()

@app.get("/health")
async def health():
    return {"status": "ok", "service": "rag-document-chatbot"}

@app.get("/collections")
async def list_collections():
    return {"collections": retriever.list_collections()}

@app.delete("/collections/{name}")
async def delete_collection(name: str):
    retriever.delete_collection(name)
    return {"status": "deleted", "collection": name}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    logger.info(f"Query: {req.query[:80]} | collection: {req.collection}")
    q_emb = await embedder.embed(req.query)
    chunks = retriever.query(req.collection, q_emb, req.top_k)
    if not chunks:
        raise HTTPException(404, f"No documents in collection '{req.collection}'")
    if req.stream:
        return StreamingResponse(llm.stream(req.query, chunks), media_type="text/plain")
    answer = await llm.generate(req.query, chunks)
    sources = [SourceReference(document=c["document"], page=c.get("page"), chunk_index=c["chunk_index"], relevance_score=c["relevance_score"]) for c in chunks]
    return ChatResponse(answer=answer, sources=sources, collection=req.collection)

import chromadb, logging
from typing import List, Dict, Any
from app.config import settings
logger = logging.getLogger(__name__)

class ChromaRetriever:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)

    def get_or_create(self, name: str):
        return self.client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})

    def list_collections(self) -> List[str]:
        return [c.name for c in self.client.list_collections()]

    def delete_collection(self, name: str):
        self.client.delete_collection(name)

    def add_chunks(self, collection: str, chunks: List[str], embeddings: List[List[float]], metadatas: List[Dict], ids: List[str]):
        col = self.get_or_create(collection)
        col.add(documents=chunks, embeddings=embeddings, metadatas=metadatas, ids=ids)
        logger.info(f"Added {len(chunks)} chunks to \"{collection}\"")

    def query(self, collection: str, embedding: List[float], top_k: int = 5) -> List[Dict]:
        col = self.get_or_create(collection)
        res = col.query(query_embeddings=[embedding], n_results=top_k, include=["documents", "metadatas", "distances"])
        results = []
        for i, doc in enumerate(res["documents"][0]):
            meta = res["metadatas"][0][i]
            dist = res["distances"][0][i]
            results.append({
                "text": doc,
                "document": meta.get("source", "unknown"),
                "page": meta.get("page"),
                "chunk_index": meta.get("chunk_index", i),
                "relevance_score": round(1 - dist, 4),
            })
        return results

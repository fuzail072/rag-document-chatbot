import httpx, logging
from typing import List
from app.config import settings
logger = logging.getLogger(__name__)

class OllamaEmbedder:
    def __init__(self):
        self.base = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_EMBED_MODEL

    async def embed(self, text: str) -> List[float]:
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(f"{self.base}/api/embeddings", json={"model": self.model, "prompt": text})
            r.raise_for_status()
            return r.json()["embedding"]

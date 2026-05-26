import httpx, json, logging
from typing import AsyncGenerator, List, Dict
from app.config import settings
logger = logging.getLogger(__name__)

SYSTEM = """Answer questions strictly from the provided document context.
If the answer is not in the context, say: "I could not find that information in the available documents."
Be concise. Reference source documents when relevant."""

def build_prompt(query: str, chunks: List[Dict]) -> str:
    ctx = "\n\n".join([f"[{c['document']} p.{c.get('page','?')}]\n{c['text']}" for c in chunks])
    return f"Context:\n{ctx}\n\nQuestion: {query}\n\nAnswer:"

class OllamaLLM:
    def __init__(self):
        self.base = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_LLM_MODEL

    async def generate(self, query: str, chunks: List[Dict]) -> str:
        async with httpx.AsyncClient(timeout=120) as c:
            r = await c.post(f"{self.base}/api/generate",
                json={"model": self.model, "prompt": build_prompt(query, chunks), "system": SYSTEM, "stream": False})
            r.raise_for_status()
            return r.json()["response"]

    async def stream(self, query: str, chunks: List[Dict]) -> AsyncGenerator[str, None]:
        async with httpx.AsyncClient(timeout=120) as c:
            async with c.stream("POST", f"{self.base}/api/generate",
                json={"model": self.model, "prompt": build_prompt(query, chunks), "system": SYSTEM, "stream": True}) as resp:
                async for line in resp.aiter_lines():
                    if line:
                        data = json.loads(line)
                        if not data.get("done"):
                            yield data.get("response", "")

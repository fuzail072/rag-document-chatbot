from typing import List
from app.config import settings

def chunk_text(text: str, size: int = None, overlap: int = None) -> List[str]:
    size = size or settings.MAX_CHUNK_SIZE
    overlap = overlap or settings.CHUNK_OVERLAP
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunks.append(" ".join(words[i:i+size]))
        i += size - overlap
    return [c for c in chunks if len(c.strip()) > 20]

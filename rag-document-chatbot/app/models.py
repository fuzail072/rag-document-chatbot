from pydantic import BaseModel, Field
from typing import List, Optional

class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    collection: str = "default"
    top_k: int = Field(default=5, ge=1, le=20)
    stream: bool = False

class SourceReference(BaseModel):
    document: str
    page: Optional[int] = None
    chunk_index: int
    relevance_score: float

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceReference]
    collection: str

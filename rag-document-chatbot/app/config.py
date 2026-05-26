from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_LLM_MODEL: str = "llama3.1:8b"
    OLLAMA_EMBED_MODEL: str = "nomic-embed-text"
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    DEFAULT_COLLECTION: str = "default"
    DEFAULT_TOP_K: int = 5
    MAX_CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 64
    class Config:
        env_file = ".env"

settings = Settings()

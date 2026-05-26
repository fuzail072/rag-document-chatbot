"""
CLI Ingestion Pipeline
Usage: python ingestion/ingest.py --collection my_docs --path ./data/
"""
import asyncio, argparse, os, uuid, logging, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ingestion.loaders import load_document
from ingestion.chunker import chunk_text
from app.embedder import OllamaEmbedder
from app.retriever import ChromaRetriever

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

async def ingest(collection: str, path: str):
    embedder, retriever = OllamaEmbedder(), ChromaRetriever()
    supported = {".pdf", ".docx", ".txt"}
    files = [os.path.join(path, f) for f in os.listdir(path) if os.path.splitext(f)[1].lower() in supported]
    if not files:
        logger.warning(f"No supported files found in {path}"); return
    total = 0
    for fp in files:
        logger.info(f"Processing: {os.path.basename(fp)}")
        try:
            pages = load_document(fp)
            chunks, embeddings, metas, ids = [], [], [], []
            for page in pages:
                for i, chunk in enumerate(chunk_text(page["text"])):
                    emb = await embedder.embed(chunk)
                    chunks.append(chunk); embeddings.append(emb)
                    metas.append({"source": page["source"], "page": page["page"], "chunk_index": i})
                    ids.append(str(uuid.uuid4()))
            retriever.add_chunks(collection, chunks, embeddings, metas, ids)
            total += len(chunks); logger.info(f"  -> {len(chunks)} chunks ingested")
        except Exception as e:
            logger.error(f"Failed {fp}: {e}")
    logger.info(f"Done. Total chunks: {total}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--collection", required=True)
    parser.add_argument("--path", required=True)
    args = parser.parse_args()
    asyncio.run(ingest(args.collection, args.path))

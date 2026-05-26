import os
from typing import List, Dict

def load_txt(path: str) -> List[Dict]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return [{"text": f.read(), "page": 1, "source": os.path.basename(path)}]

def load_pdf(path: str) -> List[Dict]:
    import fitz
    doc = fitz.open(path)
    return [{"text": p.get_text(), "page": i+1, "source": os.path.basename(path)} for i, p in enumerate(doc)]

def load_docx(path: str) -> List[Dict]:
    from docx import Document
    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return [{"text": text, "page": 1, "source": os.path.basename(path)}]

def load_document(path: str) -> List[Dict]:
    ext = os.path.splitext(path)[1].lower()
    return {".pdf": load_pdf, ".docx": load_docx, ".txt": load_txt}[ext](path)

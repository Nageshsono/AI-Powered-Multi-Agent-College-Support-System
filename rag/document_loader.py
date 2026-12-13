from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_FOLDER = BASE_DIR / "documents" / "officials"

def load_documents():
    documents = []
    if not DOCUMENT_FOLDER.exists():
        return documents
    for path in DOCUMENT_FOLDER.rglob("*.txt"):
        try:
            text = path.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError):
            continue
        if not text:
            continue
        documents.append({
            "text": text,
            "category": path.parent.name.lower(),
            "filename": path.name.lower(),
            "path": str(path)
        })
    return documents

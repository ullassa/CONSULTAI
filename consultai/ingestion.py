import PyPDF2
import pdfplumber

def load_pdf(path):
    texts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            texts.append(page.extract_text())
    return "\n".join(t for t in texts if t)


def extract_text_from_pdf(file) -> str:
    return load_pdf(file)

def extract_text_from_txt(file) -> str:
    return file.read().decode("utf-8")


def chunk_text(text: str, size: int = 800, overlap: int = 200):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end].strip())
        start += size - overlap
    return [c for c in chunks if len(c) > 20]

def load_documents(uploaded_files):
    docs = []
    for f in uploaded_files:
        if f.name.endswith(".pdf"):
            text = extract_text_from_pdf(f)
        else:
            text = extract_text_from_txt(f)
        docs.extend(chunk_text(text))
    return docs

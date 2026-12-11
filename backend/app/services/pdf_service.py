from typing import List, Tuple
from pypdf import PdfReader


def extract_pdf_pages(file_path: str) -> List[Tuple[int, str]]:
    """Extract text from each page of a PDF file. Returns list of (page_number, text)."""
    reader = PdfReader(file_path)
    pages: List[Tuple[int, str]] = []
    for idx, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        cleaned = " ".join(text.split())
        if cleaned:
            pages.append((idx, cleaned))
    return pages


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> List[str]:
    """Split text into overlapping character chunks."""
    if not text:
        return []
    chunks: List[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        chunks.append(text[start:end])
        if end >= length:
            break
        start = max(0, end - overlap)
    return chunks

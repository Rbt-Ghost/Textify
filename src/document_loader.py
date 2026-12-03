from pathlib import Path


SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf", ".docx"}


def load_document(path: Path) -> str:
    path = path.expanduser()
    if not path.is_file():
        raise ValueError(f"Document not found: {path}")

    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Unsupported file type {extension!r}; use: {allowed}")

    if extension in {".md", ".txt"}:
        text = path.read_text(encoding="utf-8-sig")
    elif extension == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    else:
        from docx import Document

        document = Document(str(path))
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        tables = [
            cell.text
            for table in document.tables
            for row in table.rows
            for cell in row.cells
        ]
        text = "\n".join(paragraphs + tables)

    if not text.strip():
        raise ValueError(f"No extractable text found in document: {path}")

    return text

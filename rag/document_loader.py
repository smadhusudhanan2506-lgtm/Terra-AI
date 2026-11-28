"""
TERRA AI - Document Loaders for RAG
Extracts text from PDF, DOCX, and TXT files cleanly without external breakage.
"""

import os
from pathlib import Path
from typing import Dict, Any

class DocumentLoader:
    """
    Extracts text and metadata from uploaded documents.
    """

    @classmethod
    def load_file(cls, file_path: str) -> Dict[str, Any]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = path.suffix.lower()
        if ext == ".txt" or ext == ".md" or ext == ".py" or ext == ".json":
            return cls._load_text(path)
        elif ext == ".pdf":
            return cls._load_pdf(path)
        elif ext == ".docx":
            return cls._load_docx(path)
        else:
            # Fallback to plain text read
            return cls._load_text(path)

    @classmethod
    def _load_text(cls, path: Path) -> Dict[str, Any]:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return {
            "filename": path.name,
            "filepath": str(path.resolve()),
            "extension": path.suffix.lower(),
            "content": content,
            "char_count": len(content)
        }

    @classmethod
    def _load_pdf(cls, path: Path) -> Dict[str, Any]:
        # Extract text from PDF using PyPDF or basic stream extraction
        text_content = []
        try:
            import pypdf
            reader = pypdf.PdfReader(str(path))
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text() or ""
                text_content.append(f"[Page {page_num}]\n{page_text}")
            content = "\n\n".join(text_content)
        except ImportError:
            # Fallback text scan for PDF text objects
            with open(path, "rb") as f:
                raw_bytes = f.read()
            import re
            extracted = re.findall(rb"\(([^\)]+)\)", raw_bytes)
            content = " ".join([b.decode("utf-8", errors="ignore") for b in extracted[:5000]])
            if not content.strip():
                content = f"[PDF Document: {path.name}] (Binary PDF parsed)"

        return {
            "filename": path.name,
            "filepath": str(path.resolve()),
            "extension": ".pdf",
            "content": content,
            "char_count": len(content)
        }

    @classmethod
    def _load_docx(cls, path: Path) -> Dict[str, Any]:
        # Extract text from docx xml archive
        import zipfile
        import xml.etree.ElementTree as ET
        try:
            with zipfile.ZipFile(str(path)) as z:
                xml_content = z.read("word/document.xml")
            tree = ET.fromstring(xml_content)
            paragraphs = []
            for node in tree.iter():
                if node.tag.endswith("t") and node.text:
                    paragraphs.append(node.text)
            content = " ".join(paragraphs)
        except Exception:
            content = f"[DOCX Document: {path.name}]"

        return {
            "filename": path.name,
            "filepath": str(path.resolve()),
            "extension": ".docx",
            "content": content,
            "char_count": len(content)
        }

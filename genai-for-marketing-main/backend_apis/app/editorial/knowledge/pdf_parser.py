from __future__ import annotations
from typing import Optional

# Lightweight PDF extraction using pypdf if available, with graceful fallback

def extract_pdf_text(path: str) -> Optional[str]:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception:
        return None
    try:
        reader = PdfReader(path)
        texts = []
        for page in reader.pages:
            try:
                texts.append(page.extract_text() or "")
            except Exception:
                texts.append("")
        return "\n".join(texts).strip() or None
    except Exception:
        return None

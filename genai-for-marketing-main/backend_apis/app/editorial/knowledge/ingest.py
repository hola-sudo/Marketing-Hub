from __future__ import annotations
import os
import hashlib
from typing import List, Optional, Tuple

from pydantic import BaseModel

from .models import Document, DocumentMeta, Chunk
from .pdf_parser import extract_pdf_text

# Phase 1 ingest: parse MD/TXT and basic PDF text extraction with pypdf fallback

class IngestResult(BaseModel):
    document: Document
    chunks: List[Chunk]


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _simple_chunk(text: str, max_chars: int = 1800) -> List[str]:
    parts: List[str] = []
    buf = []
    total = 0
    for line in text.splitlines():
        if total + len(line) + 1 > max_chars:
            parts.append("\n".join(buf).strip())
            buf = [line]
            total = len(line) + 1
        else:
            buf.append(line)
            total += len(line) + 1
    if buf:
        parts.append("\n".join(buf).strip())
    return [p for p in parts if p]


def ingest_markdown(file_path: str, cohort: Optional[str] = None, topic: Optional[str] = None) -> IngestResult:
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    meta = DocumentMeta(
        title=os.path.basename(file_path),
        source_type='md',
        uri=file_path,
        language='es',
        cohort=cohort,
        topic=topic,
        hash=_hash_text(text)
    )
    doc = Document(id=_hash_text(file_path + meta.hash), meta=meta, raw_text=text)
    pieces = _simple_chunk(text)
    chunks: List[Chunk] = []
    for idx, piece in enumerate(pieces):
        chunks.append(Chunk(
            id=_hash_text(doc.id + str(idx)),
            document_id=doc.id,
            chunk_index=idx,
            text=piece,
            headings_path=None,
            section_title=None
        ))
    return IngestResult(document=doc, chunks=chunks)


def ingest_text(file_path: str, cohort: Optional[str] = None, topic: Optional[str] = None) -> IngestResult:
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    meta = DocumentMeta(
        title=os.path.basename(file_path),
        source_type='txt',
        uri=file_path,
        language='es',
        cohort=cohort,
        topic=topic,
        hash=_hash_text(text)
    )
    doc = Document(id=_hash_text(file_path + meta.hash), meta=meta, raw_text=text)
    pieces = _simple_chunk(text)
    chunks: List[Chunk] = []
    for idx, piece in enumerate(pieces):
        chunks.append(Chunk(
            id=_hash_text(doc.id + str(idx)),
            document_id=doc.id,
            chunk_index=idx,
            text=piece
        ))
    return IngestResult(document=doc, chunks=chunks)


def ingest_file(file_path: str, cohort: Optional[str] = None, topic: Optional[str] = None) -> IngestResult:
    lower = file_path.lower()
    if lower.endswith('.md'):
        return ingest_markdown(file_path, cohort, topic)
    if lower.endswith('.txt'):
        return ingest_text(file_path, cohort, topic)
    # PDF and others: placeholder simple read if exists paired .txt
    if lower.endswith('.pdf') and os.path.exists(file_path.replace('.pdf', '.txt')):
        return ingest_text(file_path.replace('.pdf', '.txt'), cohort, topic)
    raise ValueError(f"Unsupported file type or missing extractor for {file_path}")

from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# Core domain models for Phase 1 (ingesta + RAG + citaciones)

class DocumentMeta(BaseModel):
    title: Optional[str] = None
    source_type: str = Field(..., description="pdf|md|txt|web")
    uri: Optional[str] = None
    language: Optional[str] = None
    author: Optional[str] = None
    cohort: Optional[str] = None
    topic: Optional[str] = None
    hash: Optional[str] = None

class Document(BaseModel):
    id: str
    meta: DocumentMeta
    raw_text: str

class Chunk(BaseModel):
    id: str
    document_id: str
    chunk_index: int
    text: str
    page_start: Optional[int] = None
    page_end: Optional[int] = None
    line_range: Optional[List[int]] = None
    headings_path: Optional[List[str]] = None
    section_title: Optional[str] = None
    tokens: Optional[int] = None

class Citation(BaseModel):
    id: str
    piece_id: Optional[str] = None
    section_id: Optional[str] = None
    chunk_id: Optional[str] = None
    source_url: Optional[str] = None
    page: Optional[int] = None
    line_range: Optional[List[int]] = None
    confidence: Optional[float] = None

class SearchFilters(BaseModel):
    cohort: Optional[str] = None
    topic: Optional[str] = None
    source_type: Optional[str] = None
    language: Optional[str] = None

class RetrievedContext(BaseModel):
    chunk: Chunk
    score: float
    provenance: Dict[str, Any] = {}

class SearchRequest(BaseModel):
    query: str
    filters: Optional[SearchFilters] = None
    top_k: int = 8

class SearchResponse(BaseModel):
    query: str
    contexts: List[RetrievedContext] = []

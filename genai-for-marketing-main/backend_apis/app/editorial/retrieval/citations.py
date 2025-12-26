from __future__ import annotations
from typing import List, Dict, Any
from ..knowledge.models import RetrievedContext, Citation

# Helpers to convert retrieved contexts into citation objects

def contexts_to_citations(contexts: List[RetrievedContext], piece_id: str | None = None, section_id: str | None = None) -> List[Dict[str, Any]]:
    cits: List[Dict[str, Any]] = []
    for ctx in contexts:
        ch = ctx.chunk
        cits.append({
            "chunk_id": ch.id,
            "document_id": ch.document_id,
            "chunk_index": ch.chunk_index,
            "score": ctx.score,
            "source_url": None,
            "page": ch.page_start,
            "line_range": ch.line_range,
        })
    return cits

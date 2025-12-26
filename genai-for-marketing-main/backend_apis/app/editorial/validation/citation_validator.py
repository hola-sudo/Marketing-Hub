from __future__ import annotations
from typing import List, Dict, Any, Tuple
import httpx

async def _url_ok(url: str) -> bool:
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            r = await client.head(url)
            if r.status_code >= 400:
                r = await client.get(url)
            return r.status_code < 400
    except Exception:
        return False

async def validate_citations(draft: str, citations: List[Dict[str, Any]], index=None) -> Dict[str, Any]:
    """
    Validates that citations reference either a known chunk in the index or a reachable URL.
    Computes simple metrics: coverage (% paragraphs with at least one citation id/url) and groundedness
    (share of citations that are valid).
    """
    paras = [p.strip() for p in draft.split('\n') if p.strip()]
    cited_paras = 0
    valid = 0
    total = 0
    # basic map for chunk existence
    chunk_ids = set()
    if index is not None:
        try:
            chunk_ids = {c.id for c in index.chunks}
        except Exception:
            chunk_ids = set()

    # group citations by paragraph index if present; otherwise count global
    # expected citation fields: chunk_id?, source_url?, page?, line_range?
    for cit in citations:
        total += 1
        cid = cit.get('chunk_id')
        url = cit.get('source_url')
        ok = False
        if cid and cid in chunk_ids:
            ok = True
        elif url:
            ok = await _url_ok(url)
        if ok:
            valid += 1
    # coverage por párrafo: si hay paragraph_index en citas, calcular cobertura real
    para_idx = set()
    for cit in citations:
        idx = cit.get('paragraph_index')
        if isinstance(idx, int) and 0 <= idx < len(paras):
            para_idx.add(idx)
    coverage = (len(para_idx) / len(paras)) if paras else 0.0
    groundedness = (valid / total) if total else 0.0
    issues = []
    if groundedness <= 0.7:
        issues.append("Low groundedness")
    if coverage <= 0.6 and paras:
        issues.append("Low coverage")
    return {
        "paragraphs": len(paras),
        "citations_total": total,
        "citations_valid": valid,
        "groundedness": groundedness,
        "coverage": coverage,
        "issues": issues
    }

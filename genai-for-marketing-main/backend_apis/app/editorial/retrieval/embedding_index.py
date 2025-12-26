from __future__ import annotations
from typing import List, Dict, Optional
from math import sqrt

try:
    from google import genai
    _GENAI_AVAILABLE = True
except Exception:  # pragma: no cover
    genai = None
    _GENAI_AVAILABLE = False

class EmbeddingIndex:
    """
    Minimal embedding index with optional Vertex AI (google-genai) backend.
    Falls back to a simple hashed-TF vector if embeddings are unavailable.
    Stores vectors in-memory for Phase 1.
    """
    def __init__(self, api_key: Optional[str] = None, model: str = "text-embedding-004"):
        self.model = model
        self.vectors: Dict[str, List[float]] = {}
        self.texts: Dict[str, str] = {}
        self.dim = None
        self._client = None
        if _GENAI_AVAILABLE and api_key:
            try:
                self._client = genai.Client(api_key=api_key)
            except Exception:
                self._client = None

    def _embed(self, text: str) -> List[float]:
        if self._client is not None:
            try:
                res = self._client.models.embed_content(model=self.model, contents=text)
                vec = res.embeddings[0].values  # type: ignore[attr-defined]
                self.dim = len(vec)
                return list(vec)
            except Exception:
                pass
        # Fallback: hashed-TF to fixed 256 dims
        dim = 256
        self.dim = self.dim or dim
        vec = [0.0] * dim
        for tok in text.lower().split():
            h = hash(tok) % dim
            vec[h] += 1.0
        # L2 normalize
        n = sqrt(sum(x*x for x in vec)) or 1.0
        return [x / n for x in vec]

    def add(self, item_id: str, text: str):
        self.texts[item_id] = text
        self.vectors[item_id] = self._embed(text)

    def add_batch(self, items: Dict[str, str]):
        for k, v in items.items():
            self.add(k, v)

    def _cosine(self, a: List[float], b: List[float]) -> float:
        if not a or not b:
            return 0.0
        # assume same dim
        dot = sum(x*y for x, y in zip(a, b))
        na = sqrt(sum(x*x for x in a))
        nb = sqrt(sum(y*y for y in b))
        if na == 0 or nb == 0:
            return 0.0
        return dot / (na * nb)

    def search(self, query: str, top_k: int = 8) -> List[tuple[str, float]]:
        qv = self._embed(query)
        scored: List[tuple[str, float]] = []
        for k, v in self.vectors.items():
            scored.append((k, self._cosine(qv, v)))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

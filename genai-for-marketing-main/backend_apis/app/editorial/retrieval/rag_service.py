from __future__ import annotations
from typing import List, Dict
from math import sqrt
from collections import Counter, defaultdict
from pydantic import BaseModel

from ..knowledge.models import SearchRequest, SearchResponse, RetrievedContext, Chunk
from .embedding_index import EmbeddingIndex
import os

# Phase 1: in-memory semantic retrieval with optional embeddings (Vertex AI) and TF-IDF fallback

class RagIndex(BaseModel):
    # Allow arbitrary types (EmbeddingIndex) inside Pydantic model
    model_config = {"arbitrary_types_allowed": True}
    chunks: List[Chunk] = []
    df: Dict[str, int] = {}
    N: int = 0
    vectors: Dict[str, Dict[str, float]] = {}  # chunk_id -> term -> tfidf
    embed: EmbeddingIndex | None = None

    def _tokenize(self, text: str) -> List[str]:
        return [t for t in ''.join(ch if ch.isalnum() or ch.isspace() else ' ' for ch in text.lower()).split() if len(t) > 2]

    def _recompute_vector(self, ch: Chunk):
        terms = self._tokenize(ch.text)
        tf = Counter(terms)
        vec: Dict[str, float] = {}
        for term, freq in tf.items():
            idf = 0.0
            if term in self.df and self.df[term] > 0:
                # smooth idf
                idf = 1.0 + max(0.0, (self.N / (1 + self.df[term])))
            vec[term] = (freq / max(1, len(terms))) * idf
        self.vectors[ch.id] = vec

    def add_chunks(self, new_chunks: List[Chunk]):
        # update df counts
        for ch in new_chunks:
            terms = set(self._tokenize(ch.text))
            for t in terms:
                self.df[t] = self.df.get(t, 0) + 1
        self.chunks.extend(new_chunks)
        self.N = len(self.chunks)
        # recompute vectors for new chunks (approx; we skip re-idf old vectors for speed)
        for ch in new_chunks:
            self._recompute_vector(ch)
        # build/update embedding index lazily
        if self.embed is None:
            api_key = os.getenv("GEMINI_API_KEY")
            try:
                self.embed = EmbeddingIndex(api_key=api_key)
            except Exception:
                self.embed = None
        if self.embed is not None:
            batch = {ch.id: ch.text for ch in new_chunks}
            self.embed.add_batch(batch)

    def _cosine(self, vq: Dict[str, float], vd: Dict[str, float]) -> float:
        dot = sum(vq.get(t, 0.0) * vd.get(t, 0.0) for t in vq.keys())
        n1 = sqrt(sum(x*x for x in vq.values()))
        n2 = sqrt(sum(x*x for x in vd.values()))
        if n1 == 0 or n2 == 0:
            return 0.0
        return dot / (n1 * n2)

    def search(self, req: SearchRequest) -> SearchResponse:
        terms = self._tokenize(req.query)
        tf = Counter(terms)
        vq: Dict[str, float] = {}
        for term, freq in tf.items():
            idf = 1.0 + max(0.0, (self.N / (1 + self.df.get(term, 0))))
            vq[term] = (freq / max(1, len(terms))) * idf
        # Try embedding search first if available, then rerank with TF-IDF
        scored_pairs: List[tuple[float, Chunk]] = []
        if self.embed is not None:
            emb_hits = self.embed.search(req.query, top_k=max(req.top_k*2, 8))
            id2chunk = {ch.id: ch for ch in self.chunks}
            for cid, e_score in emb_hits:
                ch = id2chunk.get(cid)
                if ch is not None:
                    scored_pairs.append((e_score, ch))
        # TF-IDF rerank/augment
        tfidf_scored = []
        for ch in self.chunks:
            vec = self.vectors.get(ch.id, {})
            score = self._cosine(vq, vec)
            if score > 0:
                tfidf_scored.append((score, ch))
        # merge by chunk id taking max score
        best: Dict[str, tuple[float, Chunk]] = {}
        for sc, ch in scored_pairs + tfidf_scored:
            prev = best.get(ch.id)
            if prev is None or sc > prev[0]:
                best[ch.id] = (sc, ch)
        final = sorted(best.values(), key=lambda x: x[0], reverse=True)
        top = final[: req.top_k]
        contexts = [RetrievedContext(chunk=ch, score=float(sc), provenance={"document_id": ch.document_id, "chunk_index": ch.chunk_index}) for sc, ch in top]
        return SearchResponse(query=req.query, contexts=contexts)

# Global in-memory index for dev
INDEX = RagIndex()

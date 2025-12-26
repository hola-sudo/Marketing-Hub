from __future__ import annotations
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# Local imports from editorial module
from .knowledge.ingest import ingest_file
from .knowledge.models import SearchRequest, SearchFilters
from .retrieval.rag_service import INDEX as RAG_INDEX
from .validation.citation_validator import validate_citations
from .agents import EditorialTeam
from .seo_engine import SEOEngine

router = APIRouter()
seo_engine = SEOEngine()

INGESTED: Dict[str, Dict[str, Any]] = {}

@router.get("/health")
async def health():
    return {"status": "ok", "module": "editorial"}

class IngestBody(BaseModel):
    file_path: str
    cohort: Optional[str] = None
    topic: Optional[str] = None

class ValidateCitationsBody(BaseModel):
    draft: str
    citations: List[Dict[str, Any]]

class StrategyBody(BaseModel):
    topic: str
    cohort: Optional[str] = None

class ResearchBody(BaseModel):
    strategy: str

@router.post("/ingest")
async def ingest_endpoint(body: IngestBody):
    try:
        result = ingest_file(body.file_path, body.cohort, body.topic)
        INGESTED[result.document.id] = {"path": body.file_path, "meta": result.document.meta.model_dump()}
        RAG_INDEX.add_chunks(result.chunks)
        return {"document_id": result.document.id, "chunks": len(result.chunks)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/search")
async def search_endpoint(query: str, cohort: Optional[str] = None, topic: Optional[str] = None, top_k: int = 8):
    try:
        filters = SearchFilters(cohort=cohort, topic=topic)
        req = SearchRequest(query=query, filters=filters, top_k=top_k)
        res = RAG_INDEX.search(req)
        return res.model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/documents")
async def list_documents():
    return [{"document_id": doc_id, **info["meta"]} for doc_id, info in INGESTED.items()]

@router.get("/chunks")
async def list_chunks(document_id: str, limit: int = 20, offset: int = 0):
    items = [c for c in RAG_INDEX.chunks if c.document_id == document_id]
    page = items[offset: offset+limit]
    return {"total": len(items), "items": [c.model_dump() for c in page]}

# Dev endpoints for web search and scraping (if configured)
@router.get("/websearch")
async def websearch(query: str, num: int = 5):
    try:
        from .tools.web_search_cse import search_cse
        return await search_cse(query, num=num)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/scrape")
async def scrape(body: Dict[str, Any]):
    try:
        from .tools.url_scraper import fetch_url
        url = body.get("url")
        return await fetch_url(url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate-citations")
async def validate_citations_ep(body: ValidateCitationsBody):
    try:
        return await validate_citations(body.draft, body.citations, index=RAG_INDEX)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Strategy / Research endpoints via agents
@router.post("/generate/strategy")
async def generate_strategy(body: StrategyBody):
    try:
        team = EditorialTeam()
        data = await team.generate_strategy(topic=body.topic, cohort=body.cohort)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate/research")
async def generate_research(body: ResearchBody):
    try:
        team = EditorialTeam()
        data = await team.generate_research(body.strategy)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

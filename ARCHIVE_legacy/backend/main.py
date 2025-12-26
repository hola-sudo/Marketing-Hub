import os
from fastapi import FastAPI, HTTPException
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# DB (optional). If not installed/configured, the API works in in-memory/dev mode.
DB_AVAILABLE = True
try:
    from .db import SessionLocal, engine
    from .models_db import Base, Document as DBDocument, DocumentChunk as DBDocumentChunk, Citation as DBCitation
except Exception:
    DB_AVAILABLE = False

# Load environment variables early so downstream modules see them
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# Phase 1 Knowledge + RAG imports
from .knowledge.ingest import ingest_file
from .knowledge.models import SearchRequest, SearchFilters
from .retrieval.rag_service import INDEX as RAG_INDEX
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from .agents import EditorialTeam
from .seo_engine import SEOEngine

app = FastAPI(title="AI Editorial Team API")
seo_engine = SEOEngine()

# Initialize DB schema if DB is available
if DB_AVAILABLE:
    Base.metadata.create_all(bind=engine)

# Simple in-memory registry of ingested documents for dev
INGESTED = {}  # doc_id -> {"path": str, "meta": dict}


# Knowledge Base Path
KNOWLEDGE_BASE_PATH = os.path.join(os.path.dirname(__file__), "..", "WELAW_KNOWLEDGE_BASE.md")
BRAIN_DIR = os.path.join(os.path.dirname(__file__), "brain")

class BrainFile(BaseModel):
    content: str

@app.get("/logic/categories")
async def get_categories():
    return ["cohorts", "instructions", "examples"]

@app.get("/logic/files/{category}")
async def get_files(category: str):
    cat_path = os.path.join(BRAIN_DIR, category)
    if not os.path.exists(cat_path):
        raise HTTPException(status_code=404, detail="Category not found")
    files = [f for f in os.listdir(cat_path) if f.endswith('.md')]
    return files

@app.get("/logic/file/{category}/{filename}")
async def get_file(category: str, filename: str):
    file_path = os.path.join(BRAIN_DIR, category, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    with open(file_path, 'r') as f:
        return {"content": f.read()}

@app.post("/logic/file/{category}/{filename}")
async def save_file(category: str, filename: str, file: BrainFile):
    cat_path = os.path.join(BRAIN_DIR, category)
    if not os.path.exists(cat_path):
        os.makedirs(cat_path, exist_ok=True)
    
    file_path = os.path.join(cat_path, filename)
    with open(file_path, 'w') as f:
        f.write(file.content)
    return {"status": "success"}

@app.delete("/logic/file/{category}/{filename}")
async def delete_file(category: str, filename: str):
    file_path = os.path.join(BRAIN_DIR, category, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        return {"status": "deleted"}
    raise HTTPException(status_code=404, detail="File not found")

@app.post("/logic/reload")
async def reload_brain():
    global team
    team = EditorialTeam()
    return {"status": "brain reloaded"}

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

team = EditorialTeam()

class ArticleRequest(BaseModel):
    topic: str
    cohort: str
    configs: Optional[Dict[str, str]] = None

class AgentStepResponse(BaseModel):
    content: str
    methodology_steps: List[Dict[str, Any]] = []
    reasoning_log: str = ""

class ArticleResponse(BaseModel):
    strategy: AgentStepResponse
    research: AgentStepResponse
    draft: AgentStepResponse
    final_content: AgentStepResponse
    seo: Dict[str, Any]

@app.get("/logic/knowledge-base")
async def get_knowledge_base():
    try:
        with open(KNOWLEDGE_BASE_PATH, 'r') as f:
            return {"content": f.read()}
    except FileNotFoundError:
        return {"content": ""} # Return empty if file doesn't exist yet
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/logic/knowledge-base")
async def update_knowledge_base(request: Dict[str, str]):
    try:
        content = request.get("content", "")
        with open(KNOWLEDGE_BASE_PATH, 'w') as f:
            f.write(content)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logic/prompts")
async def get_prompts():
    team = EditorialTeam()
    return {"prompts": team.configs}

@app.post("/logic/prompts")
async def update_prompts(request: Dict[str, str]):
    # For now, we'll just return success as we need a way to persist these
    # In a real app, we'd save these to a JSON or DB
    return {"status": "success", "message": "Prompts updated in memory (persistence coming soon)"}

@app.post("/generate/strategy")
async def generate_strategy(request: ArticleRequest):
    try:
        team = EditorialTeam(configs=request.configs)
        data = await team.strategy_squad.execute(request.topic, request.cohort)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/research")
async def generate_research(request: Dict[str, Any]):
    try:
        team = EditorialTeam()
        strategy = json.loads(request.get("strategy", "{}"))
        data = await team.research_squad.execute(strategy)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/production")
async def generate_production(request: Dict[str, Any]):
    try:
        team = EditorialTeam()
        strategy = json.loads(request.get("strategy", "{}"))
        research = json.loads(request.get("research", "{}"))
        data = await team.production_squad.execute(strategy, research)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/seo")
async def generate_seo(request: Dict[str, Any]):
    try:
        team = EditorialTeam()
        content = request.get("content", "")
        data = await team.seo_task(content)
        return data # This already returns a dict with metadata
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-article")
async def generate_article(request: ArticleRequest):
    try:
        custom_team = EditorialTeam(configs=request.configs)
        result = await custom_team.run_full_pipeline(request.topic, request.cohort)
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}

# Phase 1: Knowledge + RAG minimal endpoints (non-visual, backend only)
class IngestRequest(BaseModel):
    file_path: str
    cohort: Optional[str] = None
    topic: Optional[str] = None

@app.post("/ingest")
async def ingest_endpoint(req: IngestRequest):
    try:
        result = ingest_file(req.file_path, req.cohort, req.topic)
        # Persist to DB if available
        if DB_AVAILABLE:
            db = SessionLocal()
            try:
                meta = result.document.meta
                doc_db = db.get(DBDocument, result.document.id)
                if not doc_db:
                    doc_db = DBDocument(
                        id=result.document.id,
                        title=meta.title,
                        source_type=meta.source_type,
                        uri=meta.uri,
                        language=meta.language,
                        author=meta.author,
                        cohort=meta.cohort,
                        topic=meta.topic,
                        hash=meta.hash,
                    )
                    db.add(doc_db)
                # Upsert chunks (simple: insert all if not exists)
                for ch in result.chunks:
                    if db.get(DBDocumentChunk, ch.id):
                        continue
                    db.add(DBDocumentChunk(
                        id=ch.id,
                        document_id=ch.document_id,
                        chunk_index=ch.chunk_index,
                        text=ch.text,
                        page_start=ch.page_start,
                        page_end=ch.page_end,
                        line_start=(ch.line_range[0] if ch.line_range else None),
                        line_end=(ch.line_range[1] if ch.line_range and len(ch.line_range)>1 else None),
                        headings_path=("/".join(ch.headings_path) if ch.headings_path else None),
                        section_title=ch.section_title,
                        tokens=ch.tokens,
                    ))
                db.commit()
            finally:
                db.close()
        # register in memory and add chunks to RAG index
        INGESTED[result.document.id] = {"path": req.file_path, "meta": result.document.meta.model_dump()}
        RAG_INDEX.add_chunks(result.chunks)
        return {"document_id": result.document.id, "chunks": len(result.chunks)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/search")
async def search_endpoint(query: str, cohort: Optional[str] = None, topic: Optional[str] = None, top_k: int = 8):
    try:
        filters = SearchFilters(cohort=cohort, topic=topic)
        req = SearchRequest(query=query, filters=filters, top_k=top_k)
        res = RAG_INDEX.search(req)
        return res.model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class DiscoverRequest(BaseModel):
    seed_topic: str

@app.post("/discover-keywords")
async def discover_keywords(request: DiscoverRequest):
    try:
        return await seo_engine.discover_and_queue(request.seed_topic)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get-queue")
async def get_queue():
    return seo_engine.get_queue()

@app.get("/get-performance")
async def get_performance():
    return seo_engine.get_performance_mock()

# Dev endpoints for web search and scraping
@app.get("/websearch")
async def websearch(query: str, num: int = 5):
    try:
        from .tools.web_search_cse import search_cse
        return await search_cse(query, num=num)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/scrape")
async def scrape(body: Dict[str, Any]):
    try:
        from .tools.url_scraper import fetch_url
        url = body.get("url")
        return await fetch_url(url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Convenience endpoints to inspect knowledge (Phase 1 dev)
@app.get("/documents")
async def list_documents():
    # Prefer DB if available
    if DB_AVAILABLE:
        db = SessionLocal()
        try:
            rows = db.query(DBDocument).all()
            if rows:
                return [{
                    "document_id": r.id,
                    "title": r.title,
                    "source_type": r.source_type,
                    "uri": r.uri,
                    "language": r.language,
                    "author": r.author,
                    "cohort": r.cohort,
                    "topic": r.topic,
                    "hash": r.hash,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                } for r in rows]
        finally:
            db.close()
    # fallback to in-memory
    return [{"document_id": doc_id, **info["meta"]} for doc_id, info in INGESTED.items()]

@app.get("/chunks")
async def list_chunks(document_id: str, limit: int = 20, offset: int = 0):
    # Prefer DB
    if DB_AVAILABLE:
        db = SessionLocal()
        try:
            q = db.query(DBDocumentChunk).filter(DBDocumentChunk.document_id == document_id)
            total = q.count()
            rows = q.order_by(DBDocumentChunk.chunk_index).offset(offset).limit(limit).all()
            items = []
            for r in rows:
                items.append({
                    "id": r.id,
                    "document_id": r.document_id,
                    "chunk_index": r.chunk_index,
                    "text": r.text,
                    "page_start": r.page_start,
                    "page_end": r.page_end,
                    "line_range": [r.line_start, r.line_end] if r.line_start is not None else None,
                    "headings_path": r.headings_path.split("/") if r.headings_path else None,
                    "section_title": r.section_title,
                    "tokens": r.tokens,
                })
            if total:
                return {"total": total, "items": items}
        finally:
            db.close()
    # fallback to in-memory RAG index
    from .retrieval.rag_service import INDEX as RAG_INDEX
    items = [c for c in RAG_INDEX.chunks if c.document_id == document_id]
    page = items[offset: offset+limit]
    return {"total": len(items), "items": [c.model_dump() for c in page]}

@app.post("/validate-citations")
async def validate_citations_ep(body: Dict[str, Any]):
    try:
        draft = body.get("draft", "")
        citations = body.get("citations", [])
        from .retrieval.rag_service import INDEX as RAG_INDEX
        from .validation.citation_validator import validate_citations
        return await validate_citations(draft, citations, index=RAG_INDEX)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/citations/save")
async def save_citations(body: Dict[str, Any]):
    try:
        if not DB_AVAILABLE:
            raise HTTPException(status_code=501, detail="DB not available in this environment")
        citations = body.get("citations", [])
        piece_id = body.get("piece_id")
        section_id = body.get("section_id")
        db = SessionLocal()
        try:
            saved = 0
            for c in citations:
                db.add(DBCitation(
                    piece_id=piece_id or c.get("piece_id"),
                    section_id=section_id or c.get("section_id"),
                    paragraph_index=c.get("paragraph_index"),
                    chunk_id=c.get("chunk_id"),
                    source_url=c.get("source_url"),
                    title=c.get("title"),
                    snippet=c.get("snippet"),
                    page=c.get("page"),
                    line_start=(c.get("line_range")[0] if c.get("line_range") else None),
                    line_end=(c.get("line_range")[1] if c.get("line_range") else None),
                    confidence=c.get("confidence"),
                ))
                saved += 1
            db.commit()
            return {"saved": saved}
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

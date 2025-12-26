from __future__ import annotations
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Integer, Text, ForeignKey, DateTime, Float
from sqlalchemy.dialects.sqlite import JSON as SQLITE_JSON
from sqlalchemy.orm import relationship

from .db import Base

class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True)
    title = Column(String)
    source_type = Column(String)
    uri = Column(String)
    language = Column(String)
    author = Column(String)
    cohort = Column(String)
    topic = Column(String)
    hash = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    id = Column(String, primary_key=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"))
    chunk_index = Column(Integer)
    text = Column(Text)
    page_start = Column(Integer)
    page_end = Column(Integer)
    line_start = Column(Integer)
    line_end = Column(Integer)
    headings_path = Column(Text)  # JSON serialized as text
    section_title = Column(String)
    tokens = Column(Integer)
    document = relationship("Document", back_populates="chunks")

class Source(Base):
    __tablename__ = "sources"
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=True)
    url = Column(String, unique=False)
    domain = Column(String)
    credibility_score = Column(Float)
    last_fetched_at = Column(DateTime)

class Citation(Base):
    __tablename__ = "citations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    piece_id = Column(String)
    section_id = Column(String)
    paragraph_index = Column(Integer)  # coverage por párrafo
    chunk_id = Column(String, ForeignKey("document_chunks.id"), nullable=True)
    source_url = Column(String)
    title = Column(Text)
    snippet = Column(Text)
    page = Column(Integer)
    line_start = Column(Integer)
    line_end = Column(Integer)
    confidence = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

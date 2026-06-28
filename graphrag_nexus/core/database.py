from datetime import datetime
from typing import List, Dict, Optional
from sqlalchemy import String, JSON, DateTime, Integer, Float, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from graphrag_nexus.core.config import settings

class Base(DeclarativeBase):
    pass

class QueryLog(Base):
    __tablename__ = "query_logs"
    
    id: Mapped[str] = mapped_column(primary_key=True)
    query_text: Mapped[Optional[str]]
    query_image_hash: Mapped[Optional[str]]
    query_audio_hash: Mapped[Optional[str]]
    modality: Mapped[str] = mapped_column(String)  # text, image, audio, multimodal
    
    response_text: Mapped[str]
    response_time_ms: Mapped[int]
    retrieved_entities: Mapped[List[str]] = mapped_column(JSON)
    retrieved_chunks: Mapped[List[str]] = mapped_column(JSON)
    source_citations: Mapped[List[Dict]] = mapped_column(JSON)
    
    # Graph traversal metadata
    graph_hops: Mapped[int]
    graph_nodes_visited: Mapped[int]
    graph_communities_used: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    
    # Temporal metadata
    temporal_range_start: Mapped[Optional[datetime]]
    temporal_range_end: Mapped[Optional[datetime]]
    
    # LLM metadata
    llm_provider: Mapped[str]
    llm_model: Mapped[str]
    tokens_input: Mapped[int]
    tokens_output: Mapped[int]
    latency_llm_ms: Mapped[int]
    
    # Feedback loop
    user_feedback: Mapped[Optional[str]]
    feedback_score: Mapped[Optional[float]]
    feedback_text: Mapped[Optional[str]]
    
    # Hallucination guard
    hallucination_flags: Mapped[int]
    hallucination_score: Mapped[float]
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    session_id: Mapped[Optional[str]]

class IngestionLog(Base):
    __tablename__ = "ingestion_logs"
    
    id: Mapped[str] = mapped_column(primary_key=True)
    document_id: Mapped[str]
    filename: Mapped[str]
    file_size_bytes: Mapped[int]
    mime_type: Mapped[str]
    
    # Processing stages
    extraction_status: Mapped[str]
    entities_extracted: Mapped[int]
    relations_extracted: Mapped[int]
    chunks_created: Mapped[int]
    
    # Error tracking
    error_message: Mapped[Optional[str]]
    retry_count: Mapped[int] = mapped_column(default=0)
    
    processing_time_ms: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    completed_at: Mapped[Optional[datetime]]


engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        # For development, we'll just run sync schema creation.
        # In a real environment we'd use Alembic. 
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

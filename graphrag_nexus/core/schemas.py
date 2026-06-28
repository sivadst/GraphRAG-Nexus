from datetime import datetime
from typing import List, Dict, Any, Optional, Literal, Tuple
from pydantic import BaseModel, Field


# --- Ingestion & Chunking ---

class DocumentMetadata(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    source_url: Optional[str] = None


class Chunk(BaseModel):
    id: str
    content: str  # text, caption, or serialized table
    modality: Literal["text", "image", "audio", "table"]
    source_document: str
    page_number: Optional[int] = None
    timestamp: Optional[float] = None  # for audio/video
    bounding_box: Optional[Tuple[float, float, float, float]] = None  # for PDF images
    embedding: Optional[List[float]] = None


# --- Entities & Relations ---

class Entity(BaseModel):
    id: str
    name: str
    type: Literal["Person", "Organization", "Concept", "Chemical", "Disease", "Location", "Event", "Product", "Protein"]
    aliases: List[str] = Field(default_factory=list)
    confidence: float
    source_chunk_ids: List[str] = Field(default_factory=list)


class Relation(BaseModel):
    id: str
    source_entity_id: str
    target_entity_id: str
    type: str  # e.g. "CAUSES", "INHIBITS", "PART_OF", "CITES", "AUTHOR_OF", "LOCATED_IN", "TEMPORAL_PRECEDES", "RELATED_TO"
    properties: Dict[str, Any] = Field(default_factory=dict)
    confidence: float
    source_chunk_ids: List[str] = Field(default_factory=list)
    temporal_range: Optional[Tuple[datetime, datetime]] = None


class ExtractionResult(BaseModel):
    entities: List[Entity] = Field(default_factory=list)
    relations: List[Relation] = Field(default_factory=list)


# --- Community & GraphRAG ---

class Community(BaseModel):
    id: str
    members: List[str]


class CommunitySummary(BaseModel):
    community_id: str
    summary: str
    entities: List[str]


# --- Retrieval & Queries ---

class MultiModalQuery(BaseModel):
    text: Optional[str] = None
    image: Optional[str] = None  # base64
    audio: Optional[str] = None  # base64
    mode: Literal["local", "global"] = "local"
    temporal_range: Optional[Dict[str, str]] = None


class RetrievalResult(BaseModel):
    chunks: List[Chunk] = Field(default_factory=list)
    subgraph: Dict[str, Any] = Field(default_factory=dict)  # nodes and edges


class RetrievedSubgraph(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]


# --- Generation & Answers ---

class Answer(BaseModel):
    answer: str
    source_citations: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float
    hallucination_flags: int = 0


# --- API Models ---

class QueryRequest(BaseModel):
    text: Optional[str] = None
    image: Optional[str] = None
    audio: Optional[str] = None
    mode: Literal["local", "global"] = "local"
    temporal_range: Optional[Dict[str, str]] = None


class IngestionJob(BaseModel):
    job_id: str
    status: str


class IngestionStatus(BaseModel):
    job_id: str
    status: str
    progress: float
    details: Dict[str, Any] = Field(default_factory=dict)


class SubgraphRequest(BaseModel):
    query: str
    max_hops: int = 2


class TemporalEvent(BaseModel):
    date: datetime
    event_description: str
    related_entities: List[str]


class TemporalTimeline(BaseModel):
    entity_id: str
    events: List[TemporalEvent]


class GraphVisualization(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

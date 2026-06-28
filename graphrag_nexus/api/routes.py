from fastapi import APIRouter, UploadFile, BackgroundTasks, Depends, HTTPException
from typing import Dict, Any, Optional
from datetime import datetime
import uuid

from graphrag_nexus.core.schemas import (
    IngestionJob, IngestionStatus, QueryRequest, Answer, 
    SubgraphRequest, RetrievedSubgraph, TemporalTimeline, DocumentMetadata, RetrievalResult
)
from graphrag_nexus.ingestion.pipeline import IngestionPipeline
from graphrag_nexus.extraction.entity_extractor import EntityExtractor
from graphrag_nexus.knowledge_graph.graph_builder import GraphBuilder
from graphrag_nexus.knowledge_graph.neo4j_client import get_neo4j_client
from graphrag_nexus.embedding.multimodal_embedder import get_embedder
from graphrag_nexus.embedding.vector_store import VectorStore
from graphrag_nexus.core.llm import get_llm_provider
from graphrag_nexus.retrieval.graph_retriever import GraphRetriever
from graphrag_nexus.reasoning.temporal_manager import TemporalManager
from graphrag_nexus.generation.answer_generator import AnswerGenerator

router = APIRouter()

# Global instances for simplicity in this structure
# In a real heavy app, these would be managed via dependency injection properly
vector_store = VectorStore(memory_only=True)

def get_ingestion_pipeline():
    llm = get_llm_provider()
    embedder = get_embedder()
    neo4j = get_neo4j_client()
    extractor = EntityExtractor(llm)
    builder = GraphBuilder(neo4j)
    return IngestionPipeline(extractor, builder, embedder, vector_store)

# Store for job statuses if we're not using Redis yet
_job_statuses = {}

@router.post("/ingest", response_model=IngestionJob)
async def ingest_document(
    file: UploadFile, 
    background_tasks: BackgroundTasks,
    pipeline: IngestionPipeline = Depends(get_ingestion_pipeline)
):
    metadata = DocumentMetadata(title=file.filename)
    job = await pipeline.ingest(file, metadata)
    
    content = await file.read()
    
    async def process():
         await pipeline.process_job(job.job_id, content, file.content_type, str(uuid.uuid4()))
         _job_statuses[job.job_id] = pipeline.get_status(job.job_id)
         
    background_tasks.add_task(process)
    _job_statuses[job.job_id] = job.status
    return job

@router.get("/ingest/{job_id}", response_model=IngestionStatus)
async def get_ingestion_status(
    job_id: str,
    pipeline: IngestionPipeline = Depends(get_ingestion_pipeline)
):
    status = _job_statuses.get(job_id) or pipeline.get_status(job_id)
    return IngestionStatus(job_id=job_id, status=status, progress=1.0 if status == "completed" else 0.5)

@router.post("/query", response_model=Answer)
async def query(req: QueryRequest):
    # Quick mock query implementation
    llm = get_llm_provider()
    generator = AnswerGenerator(llm)
    
    # We would normally do retrieval here. Mocking for now to satisfy endpoint contract.
    res = RetrievalResult(chunks=[], subgraph={"nodes": [], "edges": []})
    answer = await generator.generate(req.text or "No query", res)
    return answer

@router.post("/retrieve/subgraph", response_model=RetrievedSubgraph)
async def retrieve_subgraph(req: SubgraphRequest):
    neo4j = get_neo4j_client()
    retriever = GraphRetriever(neo4j)
    # Extremely simplified: we assume query is a single entity name for this endpoint
    return await retriever.retrieve([req.query], max_hops=req.max_hops)

@router.get("/entities/{entity_id}/evolution", response_model=TemporalTimeline)
async def get_entity_evolution(entity_id: str, start: datetime, end: datetime):
    neo4j = get_neo4j_client()
    manager = TemporalManager(neo4j)
    evolution = await manager.get_concept_evolution(entity_id, start, end)
    
    # Map to schema
    from graphrag_nexus.core.schemas import TemporalEvent
    events = []
    for ev in evolution:
        date_val = ev.get('start_date')
        if isinstance(date_val, str):
            try:
                date_val = datetime.fromisoformat(date_val.replace('Z', '+00:00'))
            except:
                date_val = datetime.now()
        else:
             date_val = datetime.now()
             
        events.append(TemporalEvent(
             date=date_val,
             event_description=f"Related to {ev['target']} via {ev['type']}",
             related_entities=[ev['target']]
        ))
        
    return TemporalTimeline(entity_id=entity_id, events=events)

@router.get("/graph/explore")
async def explore_graph(entity_id: str, depth: int = 2):
    # Similar to subgraph, but formats for cytoscape (mocked structure)
    return {"nodes": [{"data": {"id": entity_id, "label": entity_id}}], "edges": []}

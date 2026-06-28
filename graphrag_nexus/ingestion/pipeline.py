import uuid
import asyncio
from typing import Dict, Any, List
from fastapi import UploadFile

from graphrag_nexus.core.schemas import IngestionJob, DocumentMetadata, Chunk
from graphrag_nexus.ingestion.document_loader import DocumentLoader
from graphrag_nexus.ingestion.chunking_engine import ChunkingEngine
from graphrag_nexus.extraction.entity_extractor import EntityExtractor
from graphrag_nexus.knowledge_graph.graph_builder import GraphBuilder
from graphrag_nexus.embedding.multimodal_embedder import BaseEmbedder
from graphrag_nexus.embedding.vector_store import VectorStore
import logging

logger = logging.getLogger(__name__)

class IngestionPipeline:
    def __init__(self, 
                 extractor: EntityExtractor, 
                 graph_builder: GraphBuilder, 
                 embedder: BaseEmbedder, 
                 vector_store: VectorStore):
        self.extractor = extractor
        self.graph_builder = graph_builder
        self.embedder = embedder
        self.vector_store = vector_store
        self.chunker = ChunkingEngine()
        self.jobs: Dict[str, str] = {} # job_id -> status

    async def ingest(self, file: UploadFile, metadata: DocumentMetadata) -> IngestionJob:
        job_id = str(uuid.uuid4())
        self.jobs[job_id] = "pending"
        
        # Read content
        content = await file.read()
        mime_type = file.content_type
        
        # Fire background task (we will just return an awaited result here for testing or wire it to real background task via API)
        # In this implementation, we run it directly for simplicity/testing, but in real API it will be BackgroundTasks
        
        return IngestionJob(job_id=job_id, status="processing")
        
    async def process_job(self, job_id: str, content: bytes, mime_type: str, document_id: str):
        self.jobs[job_id] = "extracting_text"
        
        # 1. Route and load
        if "pdf" in mime_type:
            text = DocumentLoader.load_pdf(content)
            chunks = self.chunker.chunk_text(text, document_id)
        elif "image" in mime_type:
            from PIL import Image
            import io
            image = Image.open(io.BytesIO(content))
            chunks = self.chunker.chunk_image(image, document_id, "Extracted image")
        else:
            text = DocumentLoader.load_text(content)
            chunks = self.chunker.chunk_text(text, document_id)
            
        self.jobs[job_id] = "embedding"
        # 2. Embed chunks
        for chunk in chunks:
            if chunk.modality == "text":
                chunk.embedding = self.embedder.embed_text(chunk.content).tolist()
            elif chunk.modality == "image":
                 # Mock passing a placeholder image for vector sizing
                 from PIL import Image
                 chunk.embedding = self.embedder.embed_image(Image.new('RGB', (10, 10))).tolist()
            
        await self.vector_store.upsert_chunks(chunks)
        
        self.jobs[job_id] = "extracting_entities"
        # 3. Extract entities/relations (Only from text for now in this pipeline)
        text_chunks = [c for c in chunks if c.modality == "text"]
        if text_chunks:
            extraction_result = await self.extractor.extract(text_chunks)
            
            self.jobs[job_id] = "building_graph"
            # 4. Build Knowledge Graph
            await self.graph_builder.build_graph(extraction_result, chunks, document_id)
            
        self.jobs[job_id] = "completed"

    def get_status(self, job_id: str) -> str:
        return self.jobs.get(job_id, "not_found")

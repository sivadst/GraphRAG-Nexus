from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from graphrag_nexus.core.config import settings
from graphrag_nexus.core.schemas import Chunk
from typing import List, Dict, Any, Optional
import uuid
import logging

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self, collection_name: str = "nexus_chunks", memory_only: bool = False):
        self.collection_name = collection_name
        self.dimension = settings.QDRANT_DIMENSION
        
        if memory_only:
             self.client = AsyncQdrantClient(location=":memory:")
        else:
             # Real docker deployment
             # we fall back to memory if the network connection fails for local test setups
             try:
                 self.client = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
             except Exception:
                 self.client = AsyncQdrantClient(location=":memory:")
                 
        self._initialized = False

    async def initialize_collection(self):
        if not self._initialized:
             collections = await self.client.get_collections()
             names = [c.name for c in collections.collections]
             if self.collection_name not in names:
                 await self.client.create_collection(
                     collection_name=self.collection_name,
                     vectors_config=VectorParams(size=self.dimension, distance=Distance.COSINE),
                 )
             self._initialized = True

    async def upsert_chunks(self, chunks: List[Chunk]):
        await self.initialize_collection()
        
        points = []
        for chunk in chunks:
            if chunk.embedding is not None:
                payload = chunk.model_dump(exclude={"embedding"})
                points.append(
                    PointStruct(id=str(uuid.UUID(chunk.id)) if "-" in chunk.id else str(uuid.uuid4()), vector=chunk.embedding, payload=payload)
                )
                
        if points:
             await self.client.upsert(
                 collection_name=self.collection_name,
                 points=points
             )

    async def search(self, query_vector: List[float], modality: Optional[str] = None, top_k: int = 5) -> List[Chunk]:
        await self.initialize_collection()
        
        query_filter = None
        if modality:
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="modality",
                        match=MatchValue(value=modality)
                    )
                ]
            )

        search_result = await self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=top_k
        )
        search_result = search_result.points
        
        chunks = []
        for scored_point in search_result:
             payload = scored_point.payload
             if not payload: continue
             chunk = Chunk(**payload)
             # Note: typically we don't return the embedding to save bandwidth
             chunks.append(chunk)
             
        return chunks
        
    async def close(self):
         # Qdrant client typically doesn't need explicit close in async mode but good practice if available
         pass

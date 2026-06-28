from typing import List
from PIL import Image
from graphrag_nexus.core.schemas import Chunk, RetrievalResult
from graphrag_nexus.embedding.multimodal_embedder import BaseEmbedder
from graphrag_nexus.embedding.vector_store import VectorStore
from graphrag_nexus.knowledge_graph.neo4j_client import Neo4jClient
from graphrag_nexus.retrieval.graph_retriever import GraphRetriever

class CrossModalRetriever:
    def __init__(self, embedder: BaseEmbedder, qdrant: VectorStore, neo4j: Neo4jClient):
        self.embedder = embedder
        self.qdrant = qdrant
        self.neo4j = neo4j
        self.graph_retriever = GraphRetriever(neo4j)

    async def image_to_text(self, image: Image.Image, top_k: int = 5) -> List[Chunk]:
        vector = self.embedder.embed_image(image).tolist()
        return await self.qdrant.search(vector, modality="text", top_k=top_k)

    async def image_to_images(self, image: Image.Image, top_k: int = 5) -> List[Chunk]:
        vector = self.embedder.embed_image(image).tolist()
        return await self.qdrant.search(vector, modality="image", top_k=top_k)

    async def audio_to_multimodal(self, audio_path: str, top_k: int = 5) -> RetrievalResult:
        vector = self.embedder.embed_audio(audio_path).tolist()
        chunks = await self.qdrant.search(vector, top_k=top_k)
        # Typically we'd extract entities from the audio text and do a graph search here as well
        return RetrievalResult(chunks=chunks, subgraph={})

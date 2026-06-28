import pytest
from PIL import Image
import io
from graphrag_nexus.retrieval.cross_modal_retriever import CrossModalRetriever
from graphrag_nexus.embedding.multimodal_embedder import MockEmbedder
from graphrag_nexus.embedding.vector_store import VectorStore
from graphrag_nexus.knowledge_graph.neo4j_client import InMemoryNeo4jClient
from graphrag_nexus.core.schemas import Chunk

@pytest.mark.asyncio
async def test_cross_modal_retrieval_red_circle():
    # Setup
    embedder = MockEmbedder()
    qdrant = VectorStore(memory_only=True)
    neo4j = InMemoryNeo4jClient()
    
    retriever = CrossModalRetriever(embedder, qdrant, neo4j)
    
    # Pre-populate Qdrant with target text chunk
    img_mock = Image.new('RGB', (100, 100))
    target_vec = embedder.embed_image(img_mock).tolist()
    
    chunk = Chunk(
        id="chunk_red_circle",
        content="The object is a red circle",
        modality="text",
        source_document="doc1",
        embedding=target_vec  # Force embedding match for test determinism
    )
    
    await qdrant.upsert_chunks([chunk])
    
    # Query with image
    results = await retriever.image_to_text(img_mock, top_k=1)
    
    assert len(results) > 0
    assert results[0].id == "chunk_red_circle"
    assert "red circle" in results[0].content

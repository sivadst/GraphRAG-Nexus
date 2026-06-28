import pytest
from graphrag_nexus.knowledge_graph.neo4j_client import InMemoryNeo4jClient
from graphrag_nexus.knowledge_graph.graph_builder import GraphBuilder
from graphrag_nexus.core.schemas import ExtractionResult, Entity, Relation, Chunk

@pytest.mark.asyncio
async def test_graph_building_in_memory():
    neo4j = InMemoryNeo4jClient()
    builder = GraphBuilder(neo4j)
    
    e1 = Entity(id="1", name="AI", type="Concept", confidence=0.9)
    e2 = Entity(id="2", name="GPT-3", type="Concept", confidence=0.9)
    rel = Relation(id="r1", source_entity_id="1", target_entity_id="2", type="EVOLVED_INTO", confidence=0.9)
    
    chunk = Chunk(id="c1", content="AI evolved into GPT-3", modality="text", source_document="d1")
    
    res = ExtractionResult(entities=[e1, e2], relations=[rel])
    
    await builder.build_graph(res, [chunk], "d1")
    
    # Verify mock
    assert "1" in neo4j.nodes
    assert "2" in neo4j.nodes
    assert neo4j.nodes["1"]["name"] == "AI"
    
    # Check edges
    rel_edges = [e for e in neo4j.edges if e["type"] == "EVOLVED_INTO"]
    assert len(rel_edges) == 1
    assert rel_edges[0]["source"] == "1"
    assert rel_edges[0]["target"] == "2"

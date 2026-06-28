import pytest
from datetime import datetime
from graphrag_nexus.reasoning.temporal_manager import TemporalManager
from graphrag_nexus.knowledge_graph.neo4j_client import InMemoryNeo4jClient
from graphrag_nexus.core.schemas import Relation

@pytest.mark.asyncio
async def test_temporal_evolution():
    # Setup mock
    neo4j = InMemoryNeo4jClient()
    manager = TemporalManager(neo4j)
    
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2022, 1, 1)
    
    rel1 = Relation(
        id="rel_temp_1",
        source_entity_id="e_ai",
        target_entity_id="e_gpt3",
        type="EVOLVED_INTO",
        confidence=0.9,
        temporal_range=(start_date, end_date)
    )
    
    # Store mocked entities for testing the temporal extraction directly
    neo4j.nodes["e_ai"] = {"id": "e_ai", "name": "AI", "labels": ["Entity"]}
    neo4j.nodes["e_gpt3"] = {"id": "e_gpt3", "name": "GPT-3", "labels": ["Entity"]}
    
    # Directly mock query response for concept evolution for testing logic
    async def mock_query(query, params):
        return [
            {"source": "AI", "type": "EVOLVED_INTO", "start_date": start_date.isoformat(), "end_date": end_date.isoformat(), "target": "GPT-3"}
        ]
    neo4j.query = mock_query
    
    results = await manager.get_concept_evolution("AI", datetime(2019,1,1), datetime(2023,1,1))
    
    assert len(results) == 1
    assert results[0]["source"] == "AI"
    assert results[0]["target"] == "GPT-3"

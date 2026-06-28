import pytest
from graphrag_nexus.core.llm import MockLLMProvider
from graphrag_nexus.extraction.entity_extractor import EntityExtractor
from graphrag_nexus.core.schemas import Chunk

@pytest.mark.asyncio
async def test_entity_extraction_mock():
    llm = MockLLMProvider()
    extractor = EntityExtractor(llm)
    
    chunk = Chunk(
        id="chunk_1",
        content="The side effects of drug x include nausea.",
        modality="text",
        source_document="doc_1"
    )
    
    result = await extractor.extract([chunk])
    
    assert len(result.entities) == 2
    assert any(e.name == "Drug X" for e in result.entities)
    assert any(e.name == "Nausea" for e in result.entities)
    assert len(result.relations) == 1
    assert result.relations[0].type == "CAUSES"

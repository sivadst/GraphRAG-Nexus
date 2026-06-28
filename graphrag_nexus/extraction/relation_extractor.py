from graphrag_nexus.core.schemas import Chunk, Entity, Relation
from typing import List

# In this architecture, relation extraction can either be part of the initial extraction pass
# (which we did in EntityExtractor for simplicity and LLM cost) or a separate pass.
# We include this class for completeness per the plan architecture.
class RelationExtractor:
    async def extract(self, chunks: List[Chunk], entities: List[Entity]) -> List[Relation]:
        # This can implement a secondary pass if needed.
        # For our current pipeline, the EntityExtractor extracts both simultaneously for efficiency.
        return []

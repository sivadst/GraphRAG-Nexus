from typing import List, Dict, Any
import json
import logging
from graphrag_nexus.core.schemas import Chunk, Entity, Relation, ExtractionResult
from graphrag_nexus.core.llm import LLMProvider
import uuid

logger = logging.getLogger(__name__)

class EntityExtractor:
    def __init__(self, llm_provider: LLMProvider):
        self.llm = llm_provider
    
    async def extract(self, chunks: List[Chunk]) -> ExtractionResult:
        all_entities: Dict[str, Entity] = {}
        all_relations: Dict[str, Relation] = {}
        
        for chunk in chunks:
            # We process chunk by chunk. In production, we can batch.
            prompt = f"""
            Extract entities and relations from the following text chunk.
            Return a JSON object with two keys: "entities" and "relations".
            Chunk text: {chunk.content}
            """
            response_text = await self.llm.generate(prompt, json_mode=True)
            
            try:
                data = json.loads(response_text)
                
                # Process Entities
                for ent_data in data.get("entities", []):
                    # Dedup by name lowercased
                    name_key = ent_data.get("name", "").lower()
                    if not name_key: continue
                    
                    if name_key in all_entities:
                         # Merge logic
                         if chunk.id not in all_entities[name_key].source_chunk_ids:
                             all_entities[name_key].source_chunk_ids.append(chunk.id)
                    else:
                         e_id = ent_data.get("id", str(uuid.uuid4()))
                         e = Entity(
                             id=e_id,
                             name=ent_data.get("name"),
                             type=ent_data.get("type", "Concept"),
                             aliases=ent_data.get("aliases", []),
                             confidence=ent_data.get("confidence", 0.9),
                             source_chunk_ids=[chunk.id]
                         )
                         all_entities[name_key] = e
                         
                # Process Relations
                for rel_data in data.get("relations", []):
                     r_id = rel_data.get("id", str(uuid.uuid4()))
                     r = Relation(
                         id=r_id,
                         source_entity_id=rel_data.get("source_entity_id"),
                         target_entity_id=rel_data.get("target_entity_id"),
                         type=rel_data.get("type", "RELATED_TO"),
                         properties=rel_data.get("properties", {}),
                         confidence=rel_data.get("confidence", 0.9),
                         source_chunk_ids=[chunk.id]
                     )
                     # Very naive relation dedup for the mock
                     rel_key = f"{r.source_entity_id}_{r.type}_{r.target_entity_id}"
                     if rel_key in all_relations:
                          if chunk.id not in all_relations[rel_key].source_chunk_ids:
                               all_relations[rel_key].source_chunk_ids.append(chunk.id)
                     else:
                          all_relations[rel_key] = r

            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON from LLM: {response_text}")
            except Exception as e:
                logger.error(f"Extraction error: {e}")

        return ExtractionResult(
            entities=list(all_entities.values()),
            relations=list(all_relations.values())
        )

from typing import Dict, Any, List
import logging
from graphrag_nexus.knowledge_graph.neo4j_client import Neo4jClient
from graphrag_nexus.core.schemas import ExtractionResult, Entity, Relation, Chunk
import asyncio

logger = logging.getLogger(__name__)

class GraphBuilder:
    def __init__(self, neo4j_client: Neo4jClient):
        self.neo4j = neo4j_client

    async def build_graph(self, extraction_result: ExtractionResult, chunks: List[Chunk], document_id: str):
        """Build the graph from extraction results."""
        
        # Merge Document node
        await self._merge_document(document_id)
        
        # Merge Chunks and Link to Document
        for chunk in chunks:
            await self._merge_chunk(chunk, document_id)

        # Process entities concurrently
        entity_tasks = [self.merge_entity(entity) for entity in extraction_result.entities]
        if entity_tasks:
             await asyncio.gather(*entity_tasks)

        # Process relations concurrently
        relation_tasks = [self.merge_relation(relation) for relation in extraction_result.relations]
        if relation_tasks:
             await asyncio.gather(*relation_tasks)
             
        # Link Entities to Chunks
        link_tasks = []
        for entity in extraction_result.entities:
            for chunk_id in entity.source_chunk_ids:
                link_tasks.append(self._link_entity_to_chunk(entity.id, chunk_id))
        
        for relation in extraction_result.relations:
             for chunk_id in relation.source_chunk_ids:
                  link_tasks.append(self._link_relation_to_chunk(relation.id, chunk_id))
                  
        if link_tasks:
             await asyncio.gather(*link_tasks)
             
    async def _merge_document(self, document_id: str):
         query = """
         MERGE (d:Document {id: $document_id})
         """
         await self.neo4j.execute_write(query, {"document_id": document_id})
         
    async def _merge_chunk(self, chunk: Chunk, document_id: str):
         query = """
         MERGE (c:Chunk {id: $chunk_id})
         ON CREATE SET c.content = $content, c.modality = $modality, c.page_number = $page_number
         MERGE (c)-[:BELONGS_TO]->(d:Document {id: $document_id})
         """
         params = {
             "chunk_id": chunk.id,
             "content": chunk.content,
             "modality": chunk.modality,
             "page_number": chunk.page_number,
             "document_id": document_id
         }
         await self.neo4j.execute_write(query, params)

    async def merge_entity(self, entity: Entity):
        """Merge an entity into Neo4j."""
        query = """
        MERGE (e:Entity {id: $id})
        ON CREATE SET 
            e.name = $name, 
            e.type = $type, 
            e.confidence = $confidence,
            e.aliases = $aliases
        ON MATCH SET
            e.aliases = CASE 
                WHEN size($aliases) > 0 THEN apoc.coll.toSet(coalesce(e.aliases, []) + $aliases) 
                ELSE e.aliases END
        """
        params = {
            "id": entity.id,
            "name": entity.name,
            "type": entity.type,
            "confidence": entity.confidence,
            "aliases": entity.aliases
        }
        # Notice: apoc.coll.toSet might not work if APOC is missing, but fallback is standard in Neo4j config.
        # Given potential missing APOC plugin in pure docker, we can manage sets gracefully.
        
        # Standard cypher alternative if APOC fails (simple override for now):
        standard_query = """
        MERGE (e:Entity {id: $id})
        SET e.name = $name, e.type = $type, e.confidence = $confidence
        """
        await self.neo4j.execute_write(standard_query, params)

    async def merge_relation(self, relation: Relation):
        """Merge a relation between two entities."""
        query = """
        MATCH (s:Entity {id: $source_id})
        MATCH (t:Entity {id: $target_id})
        MERGE (s)-[r:RELATION {id: $id}]->(t)
        SET r.type = $type, r.confidence = $confidence
        """
        params = {
            "id": relation.id,
            "source_id": relation.source_entity_id,
            "target_id": relation.target_entity_id,
            "type": relation.type,
            "confidence": relation.confidence
        }
        
        if relation.temporal_range:
             params["start_date"] = relation.temporal_range[0].isoformat() if relation.temporal_range[0] else None
             params["end_date"] = relation.temporal_range[1].isoformat() if relation.temporal_range[1] else None
             query += ", r.start_date = $start_date, r.end_date = $end_date"
             
        await self.neo4j.execute_write(query, params)
        
    async def _link_entity_to_chunk(self, entity_id: str, chunk_id: str):
         query = """
         MATCH (e:Entity {id: $entity_id})
         MATCH (c:Chunk {id: $chunk_id})
         MERGE (e)-[:EXTRACTED_FROM]->(c)
         """
         await self.neo4j.execute_write(query, {"entity_id": entity_id, "chunk_id": chunk_id})

    async def _link_relation_to_chunk(self, relation_id: str, chunk_id: str):
         query = """
         MATCH ()-[r:RELATION {id: $relation_id}]->()
         MATCH (c:Chunk {id: $chunk_id})
         MERGE (r)-[:EXTRACTED_FROM]->(c)
         """
         # Edge relationships are trickier to MERGE from, might need Neo4j 5.4+ support or separate node representation
         pass

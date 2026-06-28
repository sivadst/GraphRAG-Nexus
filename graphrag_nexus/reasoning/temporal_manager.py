from datetime import datetime
from typing import List, Optional, Tuple
from graphrag_nexus.knowledge_graph.neo4j_client import Neo4jClient
from graphrag_nexus.core.schemas import Relation, Entity

class TemporalManager:
    def __init__(self, neo4j_client: Neo4jClient):
        self.neo4j = neo4j_client

    async def add_temporal_edge(self, relation: Relation):
        if not relation.temporal_range:
            return
            
        start = relation.temporal_range[0].isoformat() if relation.temporal_range[0] else None
        end = relation.temporal_range[1].isoformat() if relation.temporal_range[1] else None
        
        query = """
        MATCH (s:Entity {id: $source_id})-[r:RELATION {id: $id}]->(t:Entity {id: $target_id})
        SET r.start_date = $start, r.end_date = $end
        """
        await self.neo4j.execute_write(query, {
            "source_id": relation.source_entity_id,
            "target_id": relation.target_entity_id,
            "id": relation.id,
            "start": start,
            "end": end
        })

    async def get_concept_evolution(self, entity_name: str, start: datetime, end: datetime) -> List[dict]:
        query = """
        MATCH (e:Entity {name: $entity_name})-[r:RELATION]->(e2:Entity)
        WHERE r.start_date >= $start_date AND (r.end_date <= $end_date OR r.end_date IS NULL)
        RETURN e.name as source, type(r) as type, r.start_date as start_date, r.end_date as end_date, e2.name as target
        ORDER BY r.start_date ASC
        """
        results = await self.neo4j.query(query, {
            "entity_name": entity_name,
            "start_date": start.isoformat(),
            "end_date": end.isoformat()
        })
        return results

    async def get_temporal_path(self, entity_a: str, entity_b: str, time_window: Tuple[datetime, datetime]) -> List[dict]:
        start = time_window[0].isoformat()
        end = time_window[1].isoformat()
        
        query = """
        MATCH path = shortestPath((a:Entity {name: $entity_a})-[:RELATION*..4]-(b:Entity {name: $entity_b}))
        WHERE ALL(r IN relationships(path) WHERE r.start_date >= $start_date AND (r.end_date <= $end_date OR r.end_date IS NULL))
        RETURN nodes(path) as nodes, relationships(path) as relations
        """
        return await self.neo4j.query(query, {
             "entity_a": entity_a,
             "entity_b": entity_b,
             "start_date": start,
             "end_date": end
        })

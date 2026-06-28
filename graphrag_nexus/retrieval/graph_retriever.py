from typing import List, Dict, Any, Optional
from graphrag_nexus.knowledge_graph.neo4j_client import Neo4jClient
from graphrag_nexus.core.schemas import RetrievedSubgraph
import logging

logger = logging.getLogger(__name__)

class GraphRetriever:
    def __init__(self, neo4j_client: Neo4jClient):
        self.neo4j = neo4j_client

    async def retrieve(self, entities: List[str], max_hops: int = 2) -> RetrievedSubgraph:
        if not entities:
            return RetrievedSubgraph(nodes=[], edges=[])

        # Multi-hop retrieval with pruning
        # Uses APOC path expansion or raw cypher
        query = f"""
        UNWIND $entities AS entity_name
        MATCH (start:Entity {{name: entity_name}})
        CALL apoc.path.subgraphAll(start, {{
            maxLevel: $max_hops,
            relationshipFilter: "RELATION>",
            labelFilter: "+Entity"
        }})
        YIELD nodes, relationships
        RETURN nodes, relationships
        """
        
        # Safe fallback without APOC for broad compatibility
        fallback_query = f"""
        UNWIND $entities AS entity_name
        MATCH path = (start:Entity {{name: entity_name}})-[r:RELATION*1..{max_hops}]->(end:Entity)
        RETURN nodes(path) AS nodes, relationships(path) AS relationships
        """
        
        try:
             results = await self.neo4j.query(fallback_query, {"entities": entities})
             
             unique_nodes = {}
             unique_edges = {}
             
             for record in results:
                 for node in record.get("nodes", []):
                     if node and "id" in node:
                         unique_nodes[node["id"]] = node
                 for edge in record.get("relationships", []):
                     if edge and "id" in edge:
                         unique_edges[edge["id"]] = edge
                         
             return RetrievedSubgraph(
                 nodes=list(unique_nodes.values()),
                 edges=list(unique_edges.values())
             )
        except Exception as e:
             logger.error(f"Graph retrieval failed: {e}")
             return RetrievedSubgraph(nodes=[], edges=[])

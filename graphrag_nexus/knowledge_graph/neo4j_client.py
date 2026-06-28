import asyncio
from typing import Dict, Any, List, Optional
from neo4j import AsyncGraphDatabase, AsyncSession

from graphrag_nexus.core.config import settings
import logging

logger = logging.getLogger(__name__)

class Neo4jClient:
    def __init__(self):
        self.driver = None

    async def connect(self):
        try:
            self.driver = AsyncGraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            await self.driver.verify_connectivity()
            logger.info("Connected to Neo4j successfully.")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            self.driver = None
            
    async def close(self):
        if self.driver:
            await self.driver.close()

    async def query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Execute a cypher query and return the results."""
        if not self.driver:
            raise Exception("Neo4j client is not connected.")
            
        parameters = parameters or {}
        async with self.driver.session() as session:
            result = await session.run(query, parameters)
            records = await result.data()
            return records

    async def execute_write(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Execute a write transaction cypher query."""
        if not self.driver:
            raise Exception("Neo4j client is not connected.")
            
        parameters = parameters or {}
        
        async def _write_tx(tx):
            result = await tx.run(query, parameters)
            return await result.data()

        async with self.driver.session() as session:
            records = await session.execute_write(_write_tx)
            return records

    async def check_connection(self) -> bool:
        """Check if connection is alive"""
        try:
            await self.query("RETURN 1")
            return True
        except Exception:
            return False

class InMemoryNeo4jClient(Neo4jClient):
    """
    Mock Neo4j client for tests or when Docker isn't available.
    """
    def __init__(self):
        self.nodes = {}  # type: Dict[str, Dict[str, Any]]
        self.edges = []  # type: List[Dict[str, Any]]

    async def connect(self):
        logger.info("Connected to InMemory Neo4j Client (Mock).")
        pass

    async def close(self):
        pass

    async def query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        # Basic mock query implementations based on standard needs
        
        if "MATCH (e1:Entity)-[r:RELATION]->(e2:Entity) RETURN" in query:
             return [{"source": e["source"], "target": e["target"], "type": e["type"]} for e in self.edges]
             
        # Mock finding nodes
        if "MATCH (e:Entity {id: $id})" in query:
            id = parameters.get("id")
            if id in self.nodes:
                return [self.nodes[id]]
            return []

        return []
        
    async def execute_write(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        parameters = parameters or {}
        
        if "MERGE (e:Entity {id: $id})" in query:
            id = parameters.get("id")
            if id not in self.nodes:
                self.nodes[id] = {"id": id, "labels": ["Entity"]}
                
            # Simulate SET operations
            if "name" in parameters:
                 self.nodes[id]["name"] = parameters["name"]
            if "type" in parameters:
                 self.nodes[id]["type"] = parameters["type"]
            return [self.nodes[id]]
            
        if "MERGE (s)-[r:RELATION {id: $id}]->(t)" in query:
             edge = {
                 "id": parameters.get("id"),
                 "source": parameters.get("source_id"),
                 "target": parameters.get("target_id"),
                 "type": parameters.get("type"),
                 "confidence": parameters.get("confidence")
             }
             self.edges.append(edge)
             return [edge]
             
        if "MERGE (e:Entity {id: $entity_id})-[:EXTRACTED_FROM]->(c:Chunk {id: $chunk_id})" in query:
             edge = {
                 "source": parameters.get("entity_id"),
                 "target": parameters.get("chunk_id"),
                 "type": "EXTRACTED_FROM"
             }
             self.edges.append(edge)
             return [edge]
             
        if "MERGE (c:Chunk {id: $chunk_id})-[:BELONGS_TO]->(d:Document {id: $document_id})" in query:
             edge = {
                 "source": parameters.get("chunk_id"),
                 "target": parameters.get("document_id"),
                 "type": "BELONGS_TO"
             }
             self.edges.append(edge)
             return [edge]

        return []

    async def check_connection(self) -> bool:
        return True


# Global client instance
neo4j_client = Neo4jClient()

def get_neo4j_client() -> Neo4jClient:
    """Dependency injection helper."""
    return neo4j_client

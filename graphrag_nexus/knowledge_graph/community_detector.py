from typing import List, Literal, Optional
from graphrag_nexus.core.schemas import Community, CommunitySummary
from graphrag_nexus.knowledge_graph.neo4j_client import Neo4jClient
from graphrag_nexus.core.llm import LLMProvider
import logging

logger = logging.getLogger(__name__)

class CommunityDetector:
    def __init__(self, neo4j_client: Neo4jClient, llm: LLMProvider):
        self.neo4j = neo4j_client
        self.llm = llm

    async def detect_communities(self, algorithm: Literal["leiden", "louvain"] = "leiden") -> List[Community]:
        # 1. Export entity graph
        query = "MATCH (e1:Entity)-[r:RELATION]->(e2:Entity) RETURN e1.id as source, e2.id as target, r.type as type"
        edges = await self.neo4j.query(query)
        
        if not edges:
             logger.info("No edges found for community detection.")
             return []

        # 2. Build igraph
        try:
             import igraph as ig
             g = ig.Graph.TupleList([(e['source'], e['target']) for e in edges], directed=True)
             
             # 3. Run Leiden
             partition = g.community_leiden(objective_function="modularity", weights=None)
             
             # 4. Map back to entity IDs and store
             communities = []
             for comm_idx, members in enumerate(partition):
                 community_id = f"comm_{comm_idx}"
                 member_names = [g.vs[m]['name'] for m in members]
                 await self._create_community_node(community_id, member_names)
                 communities.append(Community(id=community_id, members=member_names))
             
             return communities
        except ImportError:
             logger.warning("igraph not installed, falling back to networkx louvain")
             import networkx as nx
             G = nx.Graph()
             for e in edges:
                 G.add_edge(e['source'], e['target'])
             import networkx.algorithms.community as nx_comm
             communities_gen = nx_comm.louvain_communities(G)
             
             communities = []
             for comm_idx, members in enumerate(communities_gen):
                 community_id = f"comm_{comm_idx}"
                 member_names = list(members)
                 await self._create_community_node(community_id, member_names)
                 communities.append(Community(id=community_id, members=member_names))
                 
             return communities

    async def _create_community_node(self, community_id: str, members: List[str]):
         query = """
         MERGE (c:Community {id: $id})
         SET c.members = $members
         """
         await self.neo4j.execute_write(query, {"id": community_id, "members": members})
         
         # Link entities to community
         link_query = """
         MATCH (c:Community {id: $id})
         UNWIND $members as member_id
         MATCH (e:Entity {id: member_id})
         MERGE (e)-[:IN_COMMUNITY]->(c)
         """
         await self.neo4j.execute_write(link_query, {"id": community_id, "members": members})

    async def summarize_community(self, community_id: str) -> Optional[CommunitySummary]:
        query = """
        MATCH (c:Community {id: $id})<-[:IN_COMMUNITY]-(e:Entity)
        RETURN e.name as name, e.type as type
        """
        entities = await self.neo4j.query(query, {"id": community_id})
        
        if not entities:
             return None
             
        entity_desc = ", ".join([f"{e['name']} ({e['type']})" for e in entities])
        prompt = f"Summarize the relationship between these entities in a community: {entity_desc}"
        summary_text = await self.llm.generate(prompt)
        
        summary = CommunitySummary(
            community_id=community_id,
            summary=summary_text,
            entities=[e['name'] for e in entities]
        )
        
        # Save summary back
        save_query = """
        MATCH (c:Community {id: $id})
        SET c.summary = $summary
        """
        await self.neo4j.execute_write(save_query, {"id": community_id, "summary": summary_text})
        
        return summary

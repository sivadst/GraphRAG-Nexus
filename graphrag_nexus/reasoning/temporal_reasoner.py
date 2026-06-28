from datetime import datetime
from graphrag_nexus.knowledge_graph.neo4j_client import Neo4jClient
from graphrag_nexus.core.llm import LLMProvider
from graphrag_nexus.reasoning.temporal_manager import TemporalManager

class TemporalReasoner:
    def __init__(self, neo4j_client: Neo4jClient, llm: LLMProvider):
        self.neo4j = neo4j_client
        self.llm = llm
        self.temporal_manager = TemporalManager(neo4j_client)

    async def answer_temporal_query(self, query: str, entity: str, start: datetime, end: datetime) -> str:
        # 1. Get concept evolution
        evolution = await self.temporal_manager.get_concept_evolution(entity, start, end)
        
        # 2. Build timeline
        timeline_text = []
        for event in evolution:
            start_date = event.get('start_date', 'Unknown date')
            timeline_text.append(f"- On {start_date}, {event['source']} was related to {event['target']} (Relation: {event['type']})")
            
        timeline_str = "\n".join(timeline_text)
        
        # 3. Use LLM to synthesize narrative
        prompt = f"""
        User Query: {query}
        Timeline of {entity} from {start} to {end}:
        {timeline_str}
        
        Please synthesize a narrative explaining how the concept evolved over time based on the timeline above.
        """
        
        return await self.llm.generate(prompt)

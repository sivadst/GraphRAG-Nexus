from typing import List
from graphrag_nexus.core.schemas import Answer, RetrievalResult, Chunk
from graphrag_nexus.core.llm import LLMProvider
import numpy as np

class AnswerGenerator:
    def __init__(self, llm: LLMProvider):
        self.llm = llm

    async def generate(self, query: str, retrieval_result: RetrievalResult) -> Answer:
        context_chunks = retrieval_result.chunks
        context_str = "\n\n".join([f"[{chunk.id}] {chunk.content}" for chunk in context_chunks])
        
        # In a real scenario we'd stringify the subgraph or community summaries as well
        subgraph_nodes = retrieval_result.subgraph.get('nodes', [])
        subgraph_str = ", ".join([n.get('name', 'Unknown') for n in subgraph_nodes])
        
        prompt = f"""
        User Query: {query}
        
        Context (Source Chunks):
        {context_str}
        
        Related Graph Entities:
        {subgraph_str}
        
        Answer the query based ONLY on the provided context.
        Cite sources using the chunk IDs provided in brackets, e.g. [chunk_id].
        """
        
        answer_text = await self.llm.generate(prompt)
        
        return Answer(
            answer=answer_text,
            source_citations=[], # Will be populated by HallucinationGuard typically or post-processing
            confidence=0.9
        )


class HallucinationGuard:
    def verify(self, answer: str, context_chunks: List[Chunk], embedder) -> dict:
        # 1. Very naive claim extraction via sentence splitting
        import re
        sentences = re.split(r'(?<=[.!?]) +', answer)
        
        flags = 0
        
        # 2. Embed each sentence and check similarity against chunks
        for sentence in sentences:
            if not sentence.strip(): continue
            
            s_emb = embedder.embed_text(sentence)
            
            max_sim = 0.0
            for chunk in context_chunks:
                if chunk.embedding:
                     c_emb = np.array(chunk.embedding)
                     # Cosine similarity
                     sim = np.dot(s_emb, c_emb) / (np.linalg.norm(s_emb) * np.linalg.norm(c_emb))
                     if sim > max_sim:
                          max_sim = sim
                          
            if max_sim < 0.7:  # Threshold
                 flags += 1
                 
        return {
             "hallucination_flags": flags,
             "hallucination_score": 1.0 - (flags / max(len(sentences), 1))
        }

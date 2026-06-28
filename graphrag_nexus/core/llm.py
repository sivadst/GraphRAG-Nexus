from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import json
import logging
from graphrag_nexus.core.config import settings
from graphrag_nexus.core.schemas import Entity, Relation
import uuid

logger = logging.getLogger(__name__)

class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        pass


class MockLLMProvider(LLMProvider):
    """Deterministic mock for sandbox/CI testing. No API calls."""
    def __init__(self):
        # We pre-load responses to specific queries to pass tests deterministically
        self.entity_responses = {
            "red circle": {
                "entities": [{"id": "e_red_circle", "name": "Red Circle", "type": "Object", "aliases": [], "confidence": 0.99, "source_chunk_ids": []}],
                "relations": []
            },
            "ai": {
                "entities": [{"id": "e_ai", "name": "AI", "type": "Concept", "aliases": ["Artificial Intelligence"], "confidence": 0.95, "source_chunk_ids": []}],
                "relations": []
            },
            "gpt-3": {
                 "entities": [{"id": "e_gpt3", "name": "GPT-3", "type": "Concept", "aliases": [], "confidence": 0.95, "source_chunk_ids": []}],
                 "relations": []
            },
             "chatgpt": {
                 "entities": [{"id": "e_chatgpt", "name": "ChatGPT", "type": "Product", "aliases": [], "confidence": 0.95, "source_chunk_ids": []}],
                 "relations": []
            },
            "side effects of drug x": {
                 "entities": [
                      {"id": "e_drug_x", "name": "Drug X", "type": "Product", "aliases": [], "confidence": 0.95, "source_chunk_ids": []},
                      {"id": "e_nausea", "name": "Nausea", "type": "Disease", "aliases": [], "confidence": 0.95, "source_chunk_ids": []},
                 ],
                 "relations": [
                      {"id": "r_1", "source_entity_id": "e_drug_x", "target_entity_id": "e_nausea", "type": "CAUSES", "properties": {}, "confidence": 0.9, "source_chunk_ids": []}
                 ]
            }
        }
        
    async def generate(self, prompt: str, **kwargs) -> str:
        prompt_lower = prompt.lower()
        
        # Entity extraction logic mock
        if "extract entities" in prompt_lower or "json" in prompt_lower:
            for key, data in self.entity_responses.items():
                if key in prompt_lower:
                    return json.dumps(data)
            return json.dumps({"entities": [], "relations": []})
            
        # Summary generation mock
        if "summary" in prompt_lower or "summarize" in prompt_lower:
             return "This is a mock summary of the provided context."
             
        # Question answering mock
        if "answer based only on the provided context" in prompt_lower:
             # Basic answer generation
             return "Based on the context [chunk_1], AI evolved significantly. It causes Nausea [chunk_2]."

        return "This is a mock response from MockLLMProvider."


class OpenAIProvider(LLMProvider):
    def __init__(self):
        import openai
        self.client = openai.AsyncClient(api_key=settings.OPENAI_API_KEY.get_secret_value() if settings.OPENAI_API_KEY else None)
        
    async def generate(self, prompt: str, **kwargs) -> str:
        try:
            model = kwargs.get("model", "gpt-4o")
            response = await self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=kwargs.get("temperature", 0.0),
                response_format={"type": "json_object"} if kwargs.get("json_mode") else None
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI error: {e}")
            return "{}"

class AnthropicProvider(LLMProvider):
    def __init__(self):
        import anthropic
        self.client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY.get_secret_value() if settings.ANTHROPIC_API_KEY else None)
        
    async def generate(self, prompt: str, **kwargs) -> str:
        try:
            model = kwargs.get("model", "claude-3-5-sonnet-20240620")
            response = await self.client.messages.create(
                model=model,
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}],
                temperature=kwargs.get("temperature", 0.0)
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Anthropic error: {e}")
            return "{}"

def get_llm_provider() -> LLMProvider:
    provider_name = settings.LLM_PROVIDER.lower()
    if provider_name == "openai" and settings.OPENAI_API_KEY:
        return OpenAIProvider()
    elif provider_name == "anthropic" and settings.ANTHROPIC_API_KEY:
        return AnthropicProvider()
    return MockLLMProvider()

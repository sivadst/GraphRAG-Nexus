import hashlib
import numpy as np
from abc import ABC, abstractmethod
from PIL import Image
import pandas as pd
from typing import Union, List

from graphrag_nexus.core.config import settings

class BaseEmbedder(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> np.ndarray:
        pass
        
    @abstractmethod
    def embed_image(self, image: Image.Image) -> np.ndarray:
        pass
        
    @abstractmethod
    def embed_audio(self, audio_path: str) -> np.ndarray:
        pass
        
    def embed_table(self, df: pd.DataFrame) -> np.ndarray:
        text = df.to_markdown()
        return self.embed_text(text)


class MockEmbedder(BaseEmbedder):
    def __init__(self, dimension: int = None, seed: int = 42):
        self.dimension = dimension or settings.QDRANT_DIMENSION
        self.rng = np.random.RandomState(seed)
    
    def _hash_to_seed(self, value: str) -> int:
        return int(hashlib.md5(value.encode()).hexdigest(), 16) % (2**32 - 1)
        
    def embed_text(self, text: str) -> np.ndarray:
        self.rng.seed(self._hash_to_seed(text))
        return self.rng.randn(self.dimension).astype(np.float32)
        
    def embed_image(self, image: Image.Image) -> np.ndarray:
        # Mock embedding for image (using its size as a proxy for determinism)
        val = f"{image.width}x{image.height}"
        self.rng.seed(self._hash_to_seed(val))
        return self.rng.randn(self.dimension).astype(np.float32)
        
    def embed_audio(self, audio_path: str) -> np.ndarray:
        self.rng.seed(self._hash_to_seed(audio_path))
        return self.rng.randn(self.dimension).astype(np.float32)


class RealEmbedder(BaseEmbedder):
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.text_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.clip_model = SentenceTransformer('clip-ViT-B-32')
        
    def embed_text(self, text: str) -> np.ndarray:
        import torch
        with torch.no_grad():
             return self.text_model.encode(text)

    def embed_image(self, image: Image.Image) -> np.ndarray:
        import torch
        with torch.no_grad():
            return self.clip_model.encode(image)
            
    def embed_audio(self, audio_path: str) -> np.ndarray:
        # In a real scenario, transcribe first via whisper, then embed text
        import whisper
        model = whisper.load_model("base")
        result = model.transcribe(audio_path)
        return self.embed_text(result["text"])


def get_embedder() -> BaseEmbedder:
    if settings.EMBEDDING_MODE.lower() == "real":
        return RealEmbedder()
    return MockEmbedder()

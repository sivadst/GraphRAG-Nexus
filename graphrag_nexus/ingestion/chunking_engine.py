from typing import List, Tuple
from graphrag_nexus.core.schemas import Chunk
import uuid
import pandas as pd
from PIL import Image

class ChunkingEngine:
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap
        
    def chunk_text(self, text: str, document_id: str) -> List[Chunk]:
        """Simple sliding window chunking for text."""
        chunks = []
        words = text.split()
        for i in range(0, len(words), self.chunk_size - self.overlap):
            chunk_words = words[i:i + self.chunk_size]
            if not chunk_words: break
            content = " ".join(chunk_words)
            chunks.append(Chunk(
                id=str(uuid.uuid4()),
                content=content,
                modality="text",
                source_document=document_id
            ))
        return chunks
        
    def chunk_image(self, image: Image.Image, document_id: str, caption: str = "") -> List[Chunk]:
         return [Chunk(
             id=str(uuid.uuid4()),
             content=caption or f"Image size: {image.width}x{image.height}",
             modality="image",
             source_document=document_id
         )]
         
    def chunk_table(self, df: pd.DataFrame, document_id: str) -> List[Chunk]:
         return [Chunk(
             id=str(uuid.uuid4()),
             content=df.to_markdown(),
             modality="table",
             source_document=document_id
         )]

import io
from typing import List, Dict, Any, Optional
from graphrag_nexus.core.schemas import DocumentMetadata
import pymupdf  # fitz

class DocumentLoader:
    """Loads documents from various formats and yields text and structure."""
    
    @staticmethod
    def load_text(content: bytes) -> str:
        return content.decode('utf-8')
        
    @staticmethod
    def load_pdf(content: bytes) -> str:
        doc = pymupdf.open(stream=content, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text() + "\n"
        return text

# rag/chunker.py
from typing import List, Dict
import config


class TextChunker:
    """Split documents into smaller chunks for embedding"""

    def __init__(
            self,
            chunk_size: int = config.CHUNK_SIZE,
            overlap: int = config.CHUNK_OVERLAP
    ):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_documents(self, documents: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Chunk multiple documents"""
        chunked_docs = []

        print(f"\nChunking documents (size={self.chunk_size}, overlap={self.overlap})...")

        for doc in documents:
            chunks = self._chunk_text(doc["content"])

            for i, chunk in enumerate(chunks):
                if chunk.strip():
                    chunked_docs.append({
                        "content": chunk,
                        "source": doc["source"],
                        "chunk_id": i,
                        "metadata": {
                            "source": doc["source"],
                            "chunk": i,
                            "total_chunks": len(chunks)
                        }
                    })

        print(f"Created {len(chunked_docs)} chunks")
        return chunked_docs

    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]

            # Try to break at sentence boundary
            if end < len(text):
                # Look for period, question mark, or exclamation
                for delimiter in ['. ', '? ', '! ', '\n\n']:
                    last_delim = chunk.rfind(delimiter)
                    if last_delim > self.chunk_size * 0.5:
                        end = start + last_delim + len(delimiter)
                        chunk = text[start:end]
                        break

            chunks.append(chunk.strip())
            start = end - self.overlap

        return [c for c in chunks if c]
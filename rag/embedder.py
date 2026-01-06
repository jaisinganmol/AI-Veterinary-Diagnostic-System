# rag/embedder.py
from sentence_transformers import SentenceTransformer
from typing import List
import config


class Embedder:
    """Create vector embeddings from text"""

    def __init__(self, model_name: str = config.EMBEDDING_MODEL):
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        print(f"Embedding model ready")

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Convert texts to embeddings"""
        if not texts:
            return []

        print(f"Creating embeddings for {len(texts)} texts...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        print(f"Embeddings created")

        return embeddings.tolist()

    def embed_query(self, query: str) -> List[float]:
        """Convert a single query to embedding"""
        return self.model.encode([query])[0].tolist()
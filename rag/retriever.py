# rag/retriever.py
from typing import List, Dict
from .loader import PDFLoader
from .chunker import TextChunker
from .embedder import Embedder
from .store import VectorStore
import config


class RAGRetriever:
    """Orchestrates the complete RAG pipeline"""

    def __init__(self):
        self.loader = PDFLoader()
        self.chunker = TextChunker()
        self.embedder = Embedder()
        self.store = VectorStore()
        self.initialized = False

    def initialize(self, force_reload: bool = False):
        """Initialize the RAG system"""
        print("\n" + "=" * 60)
        print("INITIALIZING RAG SYSTEM")
        print("=" * 60)

        # Check if already populated
        doc_count = self.store.count()
        if doc_count > 0 and not force_reload:
            print(f"\nVector store already has {doc_count} chunks")
            self.initialized = True
            return True

        # Load documents
        documents = self.loader.load_documents()
        if not documents:
            print("\nNo documents loaded")
            print("Add PDF files to data/veterinary/ folder")
            return False

        # Chunk documents
        chunks = self.chunker.chunk_documents(documents)
        if not chunks:
            print("\nNo chunks created")
            return False

        # Create embeddings
        texts = [chunk['content'] for chunk in chunks]
        embeddings = self.embedder.embed_texts(texts)

        # Store in vector database
        self.store.add_documents(chunks, embeddings)

        print("\n" + "=" * 60)
        print("RAG SYSTEM READY")
        print("=" * 60 + "\n")

        self.initialized = True
        return True

    def retrieve(self, query: str, n_results: int = config.N_RESULTS) -> str:
        """Retrieve relevant context for a query"""
        if not self.initialized:
            return "RAG system not initialized"

        if config.DEBUG:
            print(f"\nRetrieving context for: '{query}'")

        # Embed query
        query_embedding = self.embedder.embed_query(query)

        # Query vector store
        results = self.store.query(query_embedding, n_results)

        if not results:
            return "No relevant information found in knowledge base."

        # Format context
        context_parts = []
        for i, result in enumerate(results, 1):
            source = result['metadata']['source']
            content = result['content']
            context_parts.append(f"[Source {i}: {source}]\n{content}")

        context = "\n\n---\n\n".join(context_parts)

        if config.DEBUG:
            print(f"Retrieved {len(results)} relevant chunks")

        return context
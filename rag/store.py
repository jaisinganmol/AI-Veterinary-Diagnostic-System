# rag/store.py
import chromadb
from chromadb.config import Settings
from typing import List, Dict
import config


class VectorStore:
    """ChromaDB vector store for document embeddings"""

    def __init__(self, collection_name: str = "vet_knowledge"):
        print(f"Initializing ChromaDB...")

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(config.CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Veterinary medical knowledge base"}
        )

        print(f"Vector store ready (collection: {collection_name})")

    def add_documents(
            self,
            documents: List[Dict[str, str]],
            embeddings: List[List[float]]
    ):
        """Add documents with embeddings to the store"""
        if not documents or not embeddings:
            print("No documents to add")
            return

        ids = [f"{doc['source']}_chunk_{doc['chunk_id']}" for doc in documents]
        contents = [doc['content'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]

        print(f"Adding {len(documents)} documents to vector store...")

        self.collection.add(
            ids=ids,
            documents=contents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"Added {len(documents)} documents")

    def query(
            self,
            query_embedding: List[float],
            n_results: int = config.N_RESULTS
    ) -> List[Dict]:
        """Query the vector store"""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )

        # Format results
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                })

        return formatted_results

    def count(self) -> int:
        """Get number of documents in collection"""
        return self.collection.count()

    def clear(self):
        """Clear all documents from collection"""
        self.client.delete_collection(self.collection.name)
        print("Vector store cleared")
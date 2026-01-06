# test_rag.py
from rag.retriever import RAGRetriever


def main():
    print("\n" + "=" * 60)
    print("🧪 TESTING RAG SYSTEM")
    print("=" * 60)

    # Initialize RAG
    rag = RAGRetriever()

    if not rag.initialize():
        print("\n❌ Failed to initialize RAG system")
        print("\n💡 Make sure you have PDF files in data/veterinary/")
        return

    # Test queries
    test_queries = [
        "What is sustainable veterinary medicine?",
        "What are the main challenges in veterinary practice?",
        "How can veterinary medicine be more sustainable?",
        "What is the role of veterinarians in public health?"
    ]

    print("\n" + "=" * 60)
    print("🔍 TESTING RETRIEVAL")
    print("=" * 60 + "\n")

    for i, query in enumerate(test_queries, 1):
        print(f"\n{'=' * 60}")
        print(f"Query {i}: {query}")
        print('=' * 60)

        context = rag.retrieve(query, n_results=2)

        print(f"\n📚 Retrieved Context:\n")
        print(context)
        print("\n")

    print("=" * 60)
    print("✅ RAG TEST COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
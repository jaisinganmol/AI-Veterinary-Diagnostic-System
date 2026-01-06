# test_adk.py
from rag.retriever import RAGRetriever  # NOTE: Assumes RAGRetriever class exists in rag/retriever.py
from agents.adk_coordinator import ADKCoordinator
from typing import Dict, List


def test_adk_system():
    """Test ADK-based agent system"""

    print("\n" + "=" * 60)
    print("🤖 TESTING ADK AGENT SYSTEM")
    print("=" * 60)

    # Initialize RAG
    # NOTE: This part assumes you have a RAGRetriever setup. 
    # For a successful test, it must be properly implemented and initialized.
    print("\n📚 Initializing RAG...")
    try:
        # Assuming RAGRetriever accepts no arguments or a specific configuration
        rag = RAGRetriever()
        # Assuming initialize method sets up the knowledge base
        if not hasattr(rag, 'initialize') or not rag.initialize():
            # Fallback if the initialize method is not present or fails
            print("⚠️ RAG initialization skipped or failed. Agents will run without RAG context.")
            rag = None
    except NameError:
        print("❌ RAGRetriever class not found. Proceeding without RAG.")
        rag = None
    except Exception as e:
        print(f"❌ RAG initialization failed: {e}. Proceeding without RAG.")
        rag = None

    # Initialize ADK coordinator
    print("\n🤖 Initializing ADK Coordinator...")
    coordinator = ADKCoordinator(rag_retriever=rag)

    # Test case: Process a complete case through Triage, Diagnostic, and Treatment
    print("\n" + "=" * 60)
    print("🐕 TEST CASE: EMERGENCY")
    print("=" * 60)

    # The coordinator prints the output from each agent sequentially
    result = coordinator.process_case(
        symptoms="Severe vomiting, bloody diarrhea, lethargy",
        history="Unvaccinated 8-month puppy",
        vitals="T: 103.5°F, HR: 140, pale gums"
    )

    # Test questions: Demonstrate ADK-style routing
    print("\n\n" + "=" * 60)
    print("❓ TEST QUESTIONS (ADK Routing)")
    print("=" * 60)

    questions = [
        "Is chocolate toxicity an emergency?",  # Routes to Triage
        "How do you treat parvovirus?",  # Routes to Treatment
        "What causes feline diabetes?",  # Routes to Diagnostic (Default)
        "Give me a differential diagnosis for acute collapse.",  # Routes to Diagnostic
        "What is the best medication for pain?",  # Routes to Treatment
    ]

    for q in questions:
        print(f"\n\nQuestion: {q}")
        print("-" * 60)
        answer = coordinator.ask_question(q)
        # The agent name is printed within the ask_question method via the router
        print(f"\n{answer}")

    # Show conversation history
    print("\n\n" + "=" * 60)
    print("📝 CONVERSATION HISTORY (Tracked by ADKCoordinator)")
    print("=" * 60)
    history: List[Dict] = coordinator.get_conversation_history()
    for i, entry in enumerate(history, 1):
        print(f"\n{i}. Query: {entry['query']}")
        print(f"   Agent: {entry['agent'].upper()}")
        print(f"   Response (Excerpt): {entry['response'][:100].replace('\n', ' ')}...")

    coordinator.clear_history()


if __name__ == "__main__":
    test_adk_system()
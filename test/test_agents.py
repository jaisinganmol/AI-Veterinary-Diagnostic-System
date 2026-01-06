# test_agents.py
from rag.retriever import RAGRetriever
from agents.coordinator import CoordinatorAgent


def test_full_case():
    """Test a complete veterinary case"""

    # Initialize RAG
    print("📚 Initializing RAG system...")
    rag = RAGRetriever()
    if not rag.initialize():
        print("❌ RAG initialization failed")
        return

    # Initialize coordinator with all agents
    print("\n🤖 Initializing AI agents...")
    coordinator = CoordinatorAgent(rag_retriever=rag)

    # Test case
    print("\n" + "=" * 60)
    print("🐕 TEST CASE: DOG WITH ACUTE ILLNESS")
    print("=" * 60)

    case_result = coordinator.process_case(
        symptoms="Severe vomiting, bloody diarrhea, lethargy, loss of appetite",
        history="8-month-old unvaccinated puppy, adopted 3 days ago",
        vitals="T: 103.5°F, HR: 140, pale gums, dehydrated"
    )

    print("\n\n" + "=" * 60)
    print("🔍 TEST: INDIVIDUAL QUESTIONS")
    print("=" * 60)

    # Test individual questions with auto-routing
    questions = [
        "Is chocolate toxicity an emergency?",
        "What's the treatment for canine parvovirus?",
        "How do you diagnose feline diabetes?"
    ]

    for question in questions:
        print(f"\n\n❓ Question: {question}")
        print("-" * 60)
        answer = coordinator.ask_question(question)
        print(f"\n{answer}")


def test_specialist_agents():
    """Test each specialist agent individually"""

    print("\n" + "=" * 60)
    print("🧪 TESTING INDIVIDUAL SPECIALIST AGENTS")
    print("=" * 60)

    # Initialize RAG
    rag = RAGRetriever()
    rag.initialize()

    from agents.triage import TriageAgent
    from agents.diagnostic import DiagnosticAgent
    from agents.treatment import TreatmentAgent

    # Test Triage Agent
    print("\n\n📋 Testing Triage Agent:")
    print("-" * 60)
    triage = TriageAgent(rag)
    result = triage.assess_urgency("Dog hit by car, not breathing well, bleeding from mouth")
    print(f"Urgency: {result['urgency']}")
    print(f"Assessment:\n{result['assessment']}")

    # Test Diagnostic Agent
    print("\n\n🔬 Testing Diagnostic Agent:")
    print("-" * 60)
    diagnostic = DiagnosticAgent(rag)
    diagnosis = diagnostic.generate_differential(
        symptoms="Increased thirst and urination, weight loss",
        history="10-year-old cat"
    )
    print(diagnosis)

    # Test Treatment Agent
    print("\n\n💊 Testing Treatment Agent:")
    print("-" * 60)
    treatment = TreatmentAgent(rag)
    protocol = treatment.recommend_treatment(
        diagnosis="Suspected canine parvovirus",
        patient_info="6-month-old puppy, unvaccinated"
    )
    print(protocol)


if __name__ == "__main__":
    print("Choose test:")
    print("1. Full case workflow (coordinator)")
    print("2. Individual specialist agents")

    choice = input("\nEnter choice (1 or 2): ")

    if choice == "1":
        test_full_case()
    elif choice == "2":
        test_specialist_agents()
    else:
        print("Invalid choice. Running full case test...")
        test_full_case()
# main.py (Final Voice-Enabled Version)
import sys
from agents.adk_coordinator import ADKCoordinator
from rag.retriever import RAGRetriever

# --- IMPORT REAL VOICE MODULES ---
from voice.listener import SpeechToText
from voice.speaker import TextToSpeech


# --- END REAL VOICE MODULES ---


def initialize_system() -> ADKCoordinator:
    """Initializes RAG, the ADK Coordinator, and the real voice components."""
    print("=" * 70)
    print("VET AI DIAGNOSTICS: SYSTEM INITIALIZING")
    print("=" * 70)

    # 1. Initialize RAG
    print("\nInitializing knowledge base...")
    rag = RAGRetriever()
    if not rag.initialize():
        print("RAG failed to initialize. Exiting.")
        sys.exit(1)

    # 2. Initialize ADK Coordinator
    print("\nInitializing AI agents (ADK Coordinator)...")
    coordinator = ADKCoordinator(rag_retriever=rag)

    # 3. Initialize Voice Components
    global stt, tts
    stt = SpeechToText()
    tts = TextToSpeech()

    print("=" * 70)
    print("SYSTEM READY")
    print("=" * 70)

    return coordinator


def run_cli(coordinator: ADKCoordinator):
    """Runs the main voice interaction loop."""

    # Greeting
    greeting = "Veterinary AI assistant ready. How can I help you?"
    print(f"\nAI: {greeting}")
    tts.speak(greeting)

    print("\nSay 'goodbye' to exit\n")

    # Voice conversation loop
    while True:
        # Listen (STT) - This uses the real microphone now
        question = stt.listen(timeout=20)

        if not question:
            continue

        # Check exit
        if any(word in question.lower() for word in ['goodbye', 'exit', 'quit', 'bye']):
            farewell = "Goodbye! Take care."
            print(f"\nAI: {farewell}")
            tts.speak(farewell)
            break

        # Process and route the question
        print(f"\nUser: {question}")
        print("-" * 70)

        # Use the ADKCoordinator for smart routing
        answer = coordinator.ask_question(question)

        print(f"\nAI:\n{answer}\n")
        tts.speak(answer)

        print("=" * 70)
        print("Ready for next question...\n")


if __name__ == "__main__":
    try:
        coordinator = initialize_system()
        run_cli(coordinator)

    except KeyboardInterrupt:
        print("\n\nInterrupted")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
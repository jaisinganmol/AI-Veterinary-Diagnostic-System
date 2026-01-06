# main_voice.py
from rag.retriever import RAGRetriever
from agents.coordinator import CoordinatorAgent
from voice.listener import SpeechToText
from voice.speaker import TextToSpeech


def main():
    print("\n" + "=" * 70)
    print("VOICE-ENABLED VETERINARY AI SYSTEM")
    print("=" * 70)

    # Initialize RAG
    print("\nInitializing knowledge base...")
    rag = RAGRetriever()
    if not rag.initialize():
        print("RAG failed to initialize")
        return

    # Initialize coordinator
    print("\nInitializing AI agents...")
    coordinator = CoordinatorAgent(rag_retriever=rag)

    # Initialize voice
    print("\nInitializing voice interface...")
    stt = SpeechToText()
    tts = TextToSpeech()

    print("\n" + "=" * 70)
    print("SYSTEM READY")
    print("=" * 70)

    # Greeting
    greeting = "Veterinary AI assistant ready. How can I help you?"
    print(f"\nAI: {greeting}")
    tts.speak(greeting)

    print("\nSay 'goodbye' to exit\n")

    # Voice conversation loop
    while True:
        # Listen
        question = stt.listen(timeout=20)

        if not question:
            continue

        # Check exit
        if any(word in question.lower() for word in ['goodbye', 'exit', 'quit', 'bye']):
            farewell = "Goodbye! Take care."
            print(f"\nAI: {farewell}")
            tts.speak(farewell)
            break

        # Process
        print(f"\nUser: {question}")
        print("-" * 70)

        answer = coordinator.ask_question(question)

        print(f"\nAI:\n{answer}\n")
        tts.speak(answer)

        print("=" * 70)
        print("Ready for next question...\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback

        traceback.print_exc()
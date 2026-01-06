"""
Streamlit Web Interface for Veterinary AI Diagnostic System
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from rag.retriever import RAGRetriever
from core.orchestrator import VetAIOrchestrator
import config

# Page configuration
st.set_page_config(
    page_title="Vet AI Diagnostics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.8rem;
        font-weight: bold;
        margin-right: 0.5rem;
    }
    .triage-badge {
        background-color: #ff4b4b;
        color: white;
    }
    .diagnostic-badge {
        background-color: #ffa500;
        color: white;
    }
    .treatment-badge {
        background-color: #00cc66;
        color: white;
    }
    .urgency-emergency {
        color: #ff0000;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .urgency-urgent {
        color: #ff8800;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .urgency-routine {
        color: #00aa00;
        font-weight: bold;
        font-size: 1.2rem;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if 'orchestrator' not in st.session_state:
        st.session_state.orchestrator = None
    if 'rag_initialized' not in st.session_state:
        st.session_state.rag_initialized = False
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'voice_enabled' not in st.session_state:
        st.session_state.voice_enabled = False


def initialize_system():
    """Initialize RAG and Orchestrator"""
    if st.session_state.orchestrator is None:
        with st.spinner("🔄 Initializing AI system..."):
            # Initialize RAG
            rag = RAGRetriever()

            try:
                if rag.initialize():
                    st.session_state.rag_initialized = True
                    st.success("✅ Knowledge base loaded")
                else:
                    st.warning("⚠️ RAG initialization failed. Add PDFs to data/veterinary/")
                    rag = None
            except Exception as e:
                st.error(f"❌ RAG Error: {e}")
                rag = None

            # Initialize orchestrator
            st.session_state.orchestrator = VetAIOrchestrator(
                rag_retriever=rag,
                enable_google_fallback=False
            )

            st.success("✅ AI system ready")


def render_agent_badge(agent_type):
    """Render colored badge for agent type"""
    badges = {
        "triage": "triage-badge",
        "diagnostic": "diagnostic-badge",
        "treatment": "treatment-badge"
    }

    badge_class = badges.get(agent_type, "diagnostic-badge")
    return f'<span class="agent-badge {badge_class}">{agent_type.upper()}</span>'


def render_urgency(urgency):
    """Render colored urgency level"""
    classes = {
        "EMERGENCY": "urgency-emergency",
        "URGENT": "urgency-urgent",
        "ROUTINE": "urgency-routine"
    }

    urgency_class = classes.get(urgency, "urgency-routine")
    return f'<span class="{urgency_class}">⚡ {urgency}</span>'


# Main app
def main():
    init_session_state()

    # Header
    st.markdown('<div class="main-header">🏥 Veterinary AI Diagnostic System</div>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("⚙️ System Controls")

        # Initialize button
        if st.button("🚀 Initialize System", type="primary", use_container_width=True):
            initialize_system()

        st.divider()

        # System status
        st.subheader("📊 System Status")
        if st.session_state.orchestrator:
            st.success("✅ AI System: Online")
            if st.session_state.rag_initialized:
                st.success("✅ RAG: Active")
            else:
                st.warning("⚠️ RAG: Inactive")
        else:
            st.error("❌ AI System: Offline")

        st.divider()

        # Voice controls
        st.subheader("🎤 Voice Interface")
        voice_available = False
        try:
            from voice.listener import SpeechToText
            from voice.speaker import TextToSpeech
            voice_available = True
            st.success("✅ Voice: Available")
        except ImportError:
            st.error("❌ Voice: Not installed")
            st.caption("Install: pip install speechrecognition pyttsx3")

        if voice_available:
            st.session_state.voice_enabled = st.toggle("Enable Voice", value=st.session_state.voice_enabled)

        st.divider()

        # History controls
        st.subheader("📜 History")
        if st.button("🗑️ Clear History", use_container_width=True):
            if st.session_state.orchestrator:
                st.session_state.orchestrator.clear_history()
            st.session_state.conversation_history = []
            st.rerun()

        # Show conversation count
        conv_count = len(st.session_state.conversation_history)
        st.metric("Conversations", conv_count)

    # Check if system is initialized
    if not st.session_state.orchestrator:
        st.info("👆 Click 'Initialize System' in the sidebar to begin")
        return

    # Main content area - tabs
    tab1, tab2, tab3, tab4 = st.tabs(["💬 Q&A", "🏥 Case Processing", "📜 History", "ℹ️ About"])

    # ========================================================================
    # TAB 1: Q&A
    # ========================================================================
    with tab1:
        st.header("Ask a Question")

        col1, col2 = st.columns([3, 1])

        with col1:
            question = st.text_input(
                "Your question:",
                placeholder="e.g., What are the symptoms of canine parvovirus?",
                label_visibility="collapsed"
            )

        with col2:
            ask_button = st.button("🔍 Ask", type="primary", use_container_width=True)

            if st.session_state.voice_enabled:
                listen_button = st.button("🎤 Listen", use_container_width=True)

        # Handle voice input
        if st.session_state.voice_enabled and 'listen_button' in locals() and listen_button:
            try:
                from voice.listener import SpeechToText
                from voice.speaker import TextToSpeech

                with st.spinner("🎤 Listening..."):
                    stt = SpeechToText()
                    spoken_question = stt.listen(timeout=10)

                    if spoken_question:
                        question = spoken_question
                        st.success(f"Heard: {question}")
                    else:
                        st.warning("No speech detected")
            except Exception as e:
                st.error(f"Voice error: {e}")

        # Handle question
        if ask_button and question:
            with st.spinner("🤖 AI is thinking..."):
                try:
                    result = st.session_state.orchestrator.ask(question)

                    # Display result
                    st.markdown("---")

                    # Agent badge
                    st.markdown(render_agent_badge(result['agent']), unsafe_allow_html=True)

                    # Answer
                    st.markdown("### Answer")
                    st.write(result['answer'])

                    # Add to history
                    st.session_state.conversation_history.append({
                        'question': question,
                        'answer': result['answer'],
                        'agent': result['agent']
                    })

                    # Voice output
                    if st.session_state.voice_enabled:
                        try:
                            from voice.speaker import TextToSpeech
                            tts = TextToSpeech()
                            tts.speak(result['answer'])
                        except Exception as e:
                            st.error(f"TTS error: {e}")

                except Exception as e:
                    st.error(f"Error: {e}")

    # ========================================================================
    # TAB 2: Case Processing
    # ========================================================================
    with tab2:
        st.header("Process Complete Case")

        with st.form("case_form"):
            symptoms = st.text_area(
                "Symptoms:",
                placeholder="e.g., Severe vomiting, bloody diarrhea, lethargy",
                height=100
            )

            col1, col2 = st.columns(2)

            with col1:
                history = st.text_area(
                    "Patient History:",
                    placeholder="e.g., 8-month-old unvaccinated puppy",
                    height=100
                )

            with col2:
                vitals = st.text_area(
                    "Vital Signs:",
                    placeholder="e.g., T: 103.5°F, HR: 140",
                    height=100
                )

            process_button = st.form_submit_button("🏥 Process Case", type="primary", use_container_width=True)

        if process_button and symptoms:
            with st.spinner("🔄 Processing case..."):
                try:
                    result = st.session_state.orchestrator.process_case(
                        symptoms=symptoms,
                        history=history,
                        vitals=vitals
                    )

                    st.markdown("---")
                    st.success("✅ Case processing complete!")

                    # Display results in expandable sections
                    with st.expander("📋 TRIAGE ASSESSMENT", expanded=True):
                        st.markdown(render_urgency(result['triage']['urgency']), unsafe_allow_html=True)
                        st.write(result['triage']['assessment'])

                    with st.expander("🔬 DIFFERENTIAL DIAGNOSIS", expanded=True):
                        st.write(result['diagnosis'])

                    with st.expander("💊 TREATMENT PROTOCOL", expanded=True):
                        st.write(result['treatment'])

                    # Download report
                    report = f"""VETERINARY CASE REPORT
{'=' * 70}

SYMPTOMS:
{symptoms}

HISTORY:
{history}

VITALS:
{vitals}

{'=' * 70}

TRIAGE ({result['triage']['urgency']}):
{result['triage']['assessment']}

{'=' * 70}

DIAGNOSIS:
{result['diagnosis']}

{'=' * 70}

TREATMENT:
{result['treatment']}
"""

                    st.download_button(
                        label="📥 Download Report",
                        data=report,
                        file_name="case_report.txt",
                        mime="text/plain"
                    )

                except Exception as e:
                    st.error(f"Error: {e}")

    # ========================================================================
    # TAB 3: History
    # ========================================================================
    with tab3:
        st.header("Conversation History")

        if not st.session_state.conversation_history:
            st.info("No conversations yet. Ask a question in the Q&A tab!")
        else:
            for i, entry in enumerate(reversed(st.session_state.conversation_history), 1):
                with st.expander(f"#{len(st.session_state.conversation_history) - i + 1}: {entry['question'][:60]}..."):
                    st.markdown(render_agent_badge(entry['agent']), unsafe_allow_html=True)
                    st.markdown("**Question:**")
                    st.write(entry['question'])
                    st.markdown("**Answer:**")
                    st.write(entry['answer'])

    # ========================================================================
    # TAB 4: About
    # ========================================================================
    with tab4:
        st.header("About This System")

        st.markdown("""
        ### 🏥 Veterinary AI Diagnostic System

        A multi-agent AI system for veterinary diagnostics powered by Claude (Anthropic).

        #### 🎯 Features
        - **Multi-Agent Architecture**: Specialized agents for Triage, Diagnosis, and Treatment
        - **RAG System**: Retrieval-Augmented Generation with ChromaDB
        - **Voice Interface**: Speech-to-text and text-to-speech capabilities
        - **Intelligent Routing**: Automatic query routing to appropriate specialists

        #### 🤖 Agents
        - **Triage Agent**: Assesses urgency and identifies emergencies
        - **Diagnostic Agent**: Generates differential diagnoses
        - **Treatment Agent**: Recommends treatment protocols

        #### ⚙️ Technology Stack
        - Claude (Anthropic) for AI reasoning
        - ChromaDB for vector storage
        - SentenceTransformers for embeddings
        - Streamlit for web interface
        - Google Speech Recognition & pyttsx3 for voice

        #### ⚠️ Disclaimer
        This system is for educational and research purposes only. 
        Always consult with licensed veterinarians for actual medical decisions.
        """)

        st.divider()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Model", config.CLAUDE_MODEL.split('-')[1].upper())
        with col2:
            st.metric("Chunk Size", config.CHUNK_SIZE)
        with col3:
            st.metric("Temperature", config.TEMPERATURE)


if __name__ == "__main__":
    main()
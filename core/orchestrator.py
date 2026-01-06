# orchestrator.py
"""
Unified orchestrator for the veterinary AI diagnostic system.
Combines multi-agent coordination, RAG retrieval, and fallback mechanisms.
"""

from typing import Dict, List, Optional, Tuple
from agents.triage import TriageAgent
from agents.diagnostic import DiagnosticAgent
from agents.treatment import TreatmentAgent
import config


class VetAIOrchestrator:
    """
    Unified orchestrator for veterinary AI diagnostic system.

    Responsibilities:
    - Route queries to appropriate specialist agents
    - Manage RAG retrieval with confidence scoring
    - Provide fallback mechanisms (Google Search optional)
    - Track conversation history
    - Process multi-step diagnostic cases
    """

    def __init__(self, rag_retriever=None, enable_google_fallback: bool = False):
        """
        Initialize the orchestrator.

        Args:
            rag_retriever: RAG retriever instance for knowledge base queries
            enable_google_fallback: Enable Google Search fallback (requires google.adk)
        """
        self.rag_retriever = rag_retriever
        self.enable_google_fallback = enable_google_fallback

        # Initialize specialist agents
        self.agents = {
            "triage": TriageAgent(rag_retriever),
            "diagnostic": DiagnosticAgent(rag_retriever),
            "treatment": TreatmentAgent(rag_retriever)
        }

        # Conversation tracking
        self.conversation_history = []

        # Import Google Search if enabled
        if self.enable_google_fallback:
            try:
                from adk_agent import google_search_answer
                self.google_search = google_search_answer
                print("✅ Google Search fallback enabled")
            except ImportError:
                print("⚠️  Google ADK not available, fallback disabled")
                self.enable_google_fallback = False
                self.google_search = None

        print("✅ VetAI Orchestrator initialized")
        print(f"   Agents: {', '.join(self.agents.keys())}")
        print(f"   RAG: {'Enabled' if rag_retriever else 'Disabled'}")
        print(f"   Google Fallback: {'Enabled' if self.enable_google_fallback else 'Disabled'}")

    # ========================================================================
    # QUERY ROUTING
    # ========================================================================

    def route_query(self, query: str) -> str:
        """
        Route query to appropriate agent based on keywords.

        Returns:
            Agent type: 'triage', 'diagnostic', or 'treatment'
        """
        query_lower = query.lower()

        # Define routing keywords
        routing_rules = {
            "triage": [
                "emergency", "urgent", "critical", "dying", "immediate",
                "collapse", "seizure", "bleeding", "trauma", "poisoning"
            ],
            "treatment": [
                "treat", "treatment", "medication", "drug", "therapy",
                "protocol", "dose", "prescription", "medicine"
            ],
            "diagnostic": [
                "diagnose", "diagnosis", "what is", "could be",
                "differential", "symptoms", "cause", "why"
            ]
        }

        # Score each agent
        scores = {agent: 0 for agent in self.agents.keys()}

        for agent_type, keywords in routing_rules.items():
            for keyword in keywords:
                if keyword in query_lower:
                    scores[agent_type] += 1

        # Get highest scoring agent
        best_agent = max(scores.items(), key=lambda x: x[1])

        # Default to diagnostic if no clear match
        if best_agent[1] == 0:
            return "diagnostic"

        return best_agent[0]

    # ========================================================================
    # QUESTION ANSWERING
    # ========================================================================

    def ask(self, question: str, agent_type: str = "auto") -> Dict[str, any]:
        """
        Ask a question and get an answer with metadata.

        Args:
            question: The user's question
            agent_type: Specific agent to use, or 'auto' for routing

        Returns:
            Dict with 'answer', 'agent', 'source', 'confidence'
        """
        # Route to appropriate agent
        if agent_type == "auto":
            agent_type = self.route_query(question)

        agent = self.agents.get(agent_type)
        if not agent:
            return {
                "answer": f"❌ Unknown agent type: {agent_type}",
                "agent": "error",
                "source": "none",
                "confidence": 0.0
            }

        if config.DEBUG:
            print(f"🔀 Routing → {agent.name}")

        # Get answer from agent
        answer = agent.query(question, use_rag=True)

        # Track in history
        self.conversation_history.append({
            "question": question,
            "agent": agent_type,
            "answer": answer
        })

        return {
            "answer": answer,
            "agent": agent_type,
            "source": "rag" if self.rag_retriever else "llm",
            "confidence": 1.0  # Could be enhanced with actual confidence scoring
        }

    def ask_with_fallback(self, question: str) -> str:
        """
        Ask a question with RAG → Google Search fallback.

        Returns:
            Answer string
        """
        # Try RAG first
        if self.rag_retriever and self.rag_retriever.initialized:
            # Get answer through appropriate agent
            result = self.ask(question)

            # For now, assume RAG answers are good
            # In production, you'd check confidence scores here
            if result["confidence"] >= 0.65:
                return result["answer"]

            print("📉 RAG confidence low, trying Google Search...")

        # Fallback to Google Search if enabled
        if self.enable_google_fallback and self.google_search:
            try:
                google_result = self.google_search(question)
                if google_result:
                    print("✅ Answer from Google Search")
                    return google_result
            except Exception as e:
                print(f"⚠️  Google Search failed: {e}")

        # Final fallback
        return self.ask(question)["answer"]

    # ========================================================================
    # CASE PROCESSING
    # ========================================================================

    def process_case(
            self,
            symptoms: str,
            history: str = "",
            vitals: str = ""
    ) -> Dict[str, any]:
        """
        Process a complete veterinary case through all agents.

        Workflow: Triage → Diagnosis → Treatment

        Returns:
            Dict containing results from each agent
        """
        print("\n" + "=" * 70)
        print("🏥 PROCESSING VETERINARY CASE")
        print("=" * 70)

        results = {
            "symptoms": symptoms,
            "history": history,
            "vitals": vitals,
            "agents_used": [],
            "triage": None,
            "diagnosis": None,
            "treatment": None
        }

        # STEP 1: Triage Assessment
        print("\n📋 STEP 1: TRIAGE ASSESSMENT")
        print("-" * 70)
        triage_result = self.agents["triage"].assess_urgency(symptoms)
        results["triage"] = triage_result
        results["agents_used"].append("triage")

        print(f"\n⚡ Urgency Level: {triage_result['urgency']}")
        print(f"\n{triage_result['assessment']}")

        # STEP 2: Differential Diagnosis
        print("\n" + "=" * 70)
        print("🔬 STEP 2: DIFFERENTIAL DIAGNOSIS")
        print("-" * 70)
        diagnosis = self.agents["diagnostic"].generate_differential(
            symptoms=symptoms,
            history=history,
            vitals=vitals
        )
        results["diagnosis"] = diagnosis
        results["agents_used"].append("diagnostic")
        print(f"\n{diagnosis}")

        # STEP 3: Treatment Protocol
        print("\n" + "=" * 70)
        print("💊 STEP 3: TREATMENT PROTOCOL")
        print("-" * 70)
        treatment = self.agents["treatment"].recommend_treatment(
            diagnosis=diagnosis,
            patient_info=f"Symptoms: {symptoms}, History: {history}"
        )
        results["treatment"] = treatment
        results["agents_used"].append("treatment")
        print(f"\n{treatment}")

        print("\n" + "=" * 70)
        print("✅ CASE PROCESSING COMPLETE")
        print(f"   Agents Used: {', '.join(results['agents_used'])}")
        print(f"   Urgency: {results['triage']['urgency']}")
        print("=" * 70)

        return results

    # ========================================================================
    # HISTORY & STATE MANAGEMENT
    # ========================================================================

    def get_history(self) -> List[Dict]:
        """Get conversation history."""
        return self.conversation_history

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        for agent in self.agents.values():
            agent.clear_history()
        print("🗑️  History cleared")

    def get_last_interaction(self) -> Optional[Dict]:
        """Get the last question/answer pair."""
        if self.conversation_history:
            return self.conversation_history[-1]
        return None

    # ========================================================================
    # UTILITY METHODS
    # ========================================================================

    def summarize_session(self) -> str:
        """Generate a summary of the current session."""
        if not self.conversation_history:
            return "No interactions in this session."

        summary = f"Session Summary:\n"
        summary += f"Total Interactions: {len(self.conversation_history)}\n"

        # Count by agent
        agent_counts = {}
        for entry in self.conversation_history:
            agent = entry["agent"]
            agent_counts[agent] = agent_counts.get(agent, 0) + 1

        summary += "\nQueries by Agent:\n"
        for agent, count in agent_counts.items():
            summary += f"  - {agent.title()}: {count}\n"

        return summary
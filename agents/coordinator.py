# agents/coordinator.py
from .triage import TriageAgent
from .diagnostic import DiagnosticAgent
from .treatment import TreatmentAgent
from typing import Dict
# NOTE: Assumes adk_agent.py is available in the Python path
from .adk_agent import google_search_answer


class CoordinatorAgent:
    """Coordinates between specialized agents and manages workflow"""

    def __init__(self, rag_retriever=None):
        # Attach RAG retriever
        self.rag_agent = rag_retriever

        # Initialize specialized agents
        self.triage_agent = TriageAgent(self.rag_agent)
        self.diagnostic_agent = DiagnosticAgent(self.rag_agent)
        self.treatment_agent = TreatmentAgent(self.rag_agent)

        print("Coordinator initialized with all specialist agents")

    def answer(self, query: str):
        """Main Q&A flow with RAG -> Google fallback"""

        # -----------------------
        # STEP 1 - Try RAG
        # -----------------------
        if self.rag_agent:
            # NOTE: Assumes rag_agent.get_answer returns (answer, score) or just answer
            result = self.rag_agent.get_answer(query)

            # Handle both possible return formats
            if isinstance(result, tuple):
                rag_answer, score = result
            else:
                rag_answer = result
                score = 1.0   # assume full confidence if no score returned

            # If confidence is OK -> return RAG response
            if score and score >= 0.65:
                return rag_answer

        print("RAG unsure -> Using Google ADK Search...")

        # -----------------------
        # STEP 2 - Google Search fallback
        # -----------------------
        google_result = google_search_answer(query)

        if google_result:
            return google_result

        # -----------------------
        # STEP 3 - Final fallback
        # -----------------------
        return "I couldn't find reliable information. Please consult a veterinarian."

    def process_case(self, symptoms: str, history: str = "", vitals: str = "") -> Dict:
        """Process a complete veterinary case through all agents"""

        print("\n" + "=" * 60)
        print("PROCESSING VETERINARY CASE")
        print("=" * 60)

        results = {}

        # STEP 1: TRIAGE
        print("\nSTEP 1: TRIAGE ASSESSMENT")
        triage_result = self.triage_agent.assess_urgency(symptoms)
        results['triage'] = triage_result

        # STEP 2: DIAGNOSIS
        print("\nSTEP 2: DIFFERENTIAL DIAGNOSIS")
        diagnosis = self.diagnostic_agent.generate_differential(
            symptoms=symptoms, history=history, vitals=vitals
        )
        results['diagnosis'] = diagnosis

        # STEP 3: TREATMENT
        print("\nSTEP 3: TREATMENT PROTOCOL")
        treatment = self.treatment_agent.recommend_treatment(
            diagnosis=diagnosis,
            patient_info=f"Symptoms: {symptoms}, History: {history}"
        )
        results['treatment'] = treatment

        print("\n" + "=" * 60)
        print("CASE PROCESSING COMPLETE")
        print("=" * 60)

        return results

    def ask_question(self, question: str, specialist: str = "auto") -> str:
        """Ask a question to a specific specialist or auto-route"""

        # Auto-routing logic
        if specialist == "auto":
            q = question.lower()

            if any(w in q for w in ['emergency', 'urgent', 'critical', 'dying']):
                specialist = "triage"
            elif any(w in q for w in ['diagnose', 'diagnosis', 'what is', 'could be', 'differential']):
                specialist = "diagnostic"
            elif any(w in q for w in ['treat', 'treatment', 'medication', 'drug', 'therapy']):
                specialist = "treatment"
            else:
                specialist = "diagnostic"

        # Route
        if specialist == "triage":
            agent = self.triage_agent
        elif specialist == "diagnostic":
            agent = self.diagnostic_agent
        elif specialist == "treatment":
            agent = self.treatment_agent
        else:
            return "Unknown specialist. Choose: triage, diagnostic, or treatment."

        print(f"\nRouting to: {agent.name}")
        return agent.query(question, use_rag=True)
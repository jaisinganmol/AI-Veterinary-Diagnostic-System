# agents/adk_coordinator.py
from typing import Dict, List
from .triage import TriageAgent
from .diagnostic import DiagnosticAgent
from .treatment import TreatmentAgent


class ADKCoordinator:
    """
    Coordinator using ADK principles but with our custom agents
    This follows Google ADK patterns for agent orchestration
    """

    def __init__(self, rag_retriever=None):
        self.rag_retriever = rag_retriever

        # Initialize specialist agents
        self.agents = {
            "triage": TriageAgent(rag_retriever),
            "diagnostic": DiagnosticAgent(rag_retriever),
            "treatment": TreatmentAgent(rag_retriever)
        }

        self.conversation_history = []

        print("ADK-style Coordinator initialized")

    def route_query(self, query: str) -> str:
        """
        Route query to appropriate agent using ADK routing logic
        """
        query_lower = query.lower()

        # ADK-style routing rules
        routing_map = {
            "triage": ["emergency", "urgent", "critical", "dying", "immediate"],
            "diagnostic": ["diagnose", "diagnosis", "what is", "could be", "differential", "symptoms"],
            "treatment": ["treat", "treatment", "medication", "drug", "therapy", "protocol"]
        }

        # Score each agent
        scores = {agent: 0 for agent in self.agents.keys()}

        for agent_type, keywords in routing_map.items():
            for keyword in keywords:
                if keyword in query_lower:
                    scores[agent_type] += 1

        # Get highest scoring agent
        best_agent = max(scores.items(), key=lambda x: x[1])

        if best_agent[1] == 0:
            # Default to diagnostic for general questions
            return "diagnostic"

        return best_agent[0]

    def process_case(
            self,
            symptoms: str,
            history: str = "",
            vitals: str = ""
    ) -> Dict:
        """
        Process case through multiple agents (ADK multi-agent pattern)
        """
        print("\n" + "=" * 60)
        print("ADK MULTI-AGENT CASE PROCESSING")
        print("=" * 60)

        results = {
            "agents_used": [],
            "triage": None,
            "diagnosis": None,
            "treatment": None
        }

        # Step 1: Triage (always first)
        print("\nAGENT: TRIAGE")
        print("-" * 60)
        triage_result = self.agents["triage"].assess_urgency(symptoms)
        results["triage"] = triage_result
        results["agents_used"].append("triage")
        print(f"\nUrgency: {triage_result['urgency']}")
        print(f"\n{triage_result['assessment']}")

        # Step 2: Diagnostic
        print("\n" + "=" * 60)
        print("AGENT: DIAGNOSTIC")
        print("-" * 60)
        diagnosis = self.agents["diagnostic"].generate_differential(
            symptoms=symptoms,
            history=history,
            vitals=vitals
        )
        results["diagnosis"] = diagnosis
        results["agents_used"].append("diagnostic")
        print(f"\n{diagnosis}")

        # Step 3: Treatment
        print("\n" + "=" * 60)
        print("AGENT: TREATMENT")
        print("-" * 60)
        treatment = self.agents["treatment"].recommend_treatment(
            diagnosis=diagnosis,
            patient_info=f"Symptoms: {symptoms}, History: {history}"
        )
        results["treatment"] = treatment
        results["agents_used"].append("treatment")
        print(f"\n{treatment}")

        print("\n" + "=" * 60)
        print("ADK CASE PROCESSING COMPLETE")
        print(f"Agents used: {', '.join(results['agents_used'])}")
        print("=" * 60)

        return results

    def ask_question(self, question: str) -> str:
        """
        Ask question with ADK-style routing
        """
        # Route to appropriate agent
        agent_type = self.route_query(question)
        agent = self.agents[agent_type]

        print(f"\nADK Router -> {agent.name}")

        # Get response
        response = agent.query(question, use_rag=True)

        # Track in conversation history (ADK pattern)
        self.conversation_history.append({
            "query": question,
            "agent": agent_type,
            "response": response
        })

        return response

    def get_conversation_history(self) -> List[Dict]:
        """Get full conversation history (ADK pattern)"""
        return self.conversation_history

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        for agent in self.agents.values():
            agent.clear_history()
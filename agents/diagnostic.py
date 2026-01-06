# agents/diagnostic.py
from .base_agent import BaseAgent
from typing import List, Dict


class DiagnosticAgent(BaseAgent):
    """Performs differential diagnosis and clinical reasoning"""

    def __init__(self, rag_retriever=None):
        system_prompt = """You are a Veterinary Diagnostic Specialist. Your role is to:

1. Perform systematic differential diagnosis
2. Consider all possible conditions based on symptoms
3. Rank diagnoses by likelihood
4. Recommend diagnostic tests to confirm/rule out conditions
5. Use clinical reasoning and pattern recognition

Provide:
- Differential Diagnoses (ranked by probability)
- Key Distinguishing Features
- Recommended Diagnostic Tests
- Clinical Reasoning Process

Be thorough, systematic, and evidence-based."""

        super().__init__(
            name="Diagnostic Agent",
            role="Differential Diagnosis Specialist",
            system_prompt=system_prompt,
            rag_retriever=rag_retriever
        )

    def generate_differential(
            self,
            symptoms: str,
            history: str = "",
            vitals: str = ""
    ) -> str:
        """Generate differential diagnosis"""

        case_info = f"""
Patient Presentation:
- Symptoms: {symptoms}
{f"- History: {history}" if history else ""}
{f"- Vitals: {vitals}" if vitals else ""}

Please provide a differential diagnosis with reasoning."""

        return self.query(case_info, use_rag=True)

    def suggest_tests(self, diagnosis_context: str) -> str:
        """Suggest diagnostic tests"""
        query = f"Based on this differential diagnosis, what diagnostic tests would you recommend?\n\n{diagnosis_context}"
        return self.query(query, use_rag=True)
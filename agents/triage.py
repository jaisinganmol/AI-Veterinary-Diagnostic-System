# agents/triage.py
from typing import Dict

from .base_agent import BaseAgent


class TriageAgent(BaseAgent):
    """Assesses urgency and determines if case is emergency"""

    def __init__(self, rag_retriever=None):
        system_prompt = """You are a Veterinary Triage Specialist. Your role is to:

1. Assess the URGENCY of the case (EMERGENCY, URGENT, ROUTINE)
2. Identify life-threatening conditions
3. Determine if immediate intervention is needed
4. Flag critical vital signs or symptoms

Provide:
- Urgency Level (EMERGENCY/URGENT/ROUTINE)
- Risk Assessment
- Immediate Actions Required
- Time Sensitivity

Be direct and concise. Lives may depend on quick assessment."""

        super().__init__(
            name="Triage Agent",
            role="Emergency Assessment Specialist",
            system_prompt=system_prompt,
            rag_retriever=rag_retriever
        )

    def assess_urgency(self, symptoms: str) -> Dict:
        """Assess urgency of presenting symptoms"""
        query = f"Assess the urgency of these symptoms and vital signs: {symptoms}"
        response = self.query(query, use_rag=True)

        # Parse urgency level (simple approach)
        urgency = "ROUTINE"
        if "EMERGENCY" in response.upper():
            urgency = "EMERGENCY"
        elif "URGENT" in response.upper():
            urgency = "URGENT"

        return {
            "urgency": urgency,
            "assessment": response
        }
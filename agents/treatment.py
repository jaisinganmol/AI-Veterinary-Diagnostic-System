# agents/treatment.py
from .base_agent import BaseAgent


class TreatmentAgent(BaseAgent):
    """Recommends treatment protocols and medications"""

    def __init__(self, rag_retriever=None):
        system_prompt = """You are a Veterinary Treatment Specialist. Your role is to:

1. Recommend evidence-based treatment protocols
2. Suggest appropriate medications with dosages
3. Provide supportive care recommendations
4. Outline monitoring parameters
5. Discuss prognosis

Provide:
- Treatment Protocol (step-by-step)
- Medications (drug, dose, route, frequency)
- Supportive Care
- Monitoring Plan
- Expected Outcomes & Prognosis

Be specific, practical, and evidence-based. Include drug dosages and administration routes."""

        super().__init__(
            name="Treatment Agent",
            role="Treatment Protocol Specialist",
            system_prompt=system_prompt,
            rag_retriever=rag_retriever
        )

    def recommend_treatment(
            self,
            diagnosis: str,
            patient_info: str = ""
    ) -> str:
        """Recommend treatment protocol"""

        treatment_query = f"""
Diagnosis: {diagnosis}
{f"Patient Information: {patient_info}" if patient_info else ""}

Please provide a comprehensive treatment protocol."""

        return self.query(treatment_query, use_rag=True)

    def check_drug_interactions(self, medications: str) -> str:
        """Check for drug interactions"""
        query = f"Check for potential interactions and contraindications for these medications: {medications}"
        return self.query(query, use_rag=True)
from google.adk.agents import Agent
from google.adk.tools import google_search

# NOTE: This file is assumed to be in the project root or accessible via Python path
search_agent = Agent(
    name="google_fallback_agent",
    model="gemini-3-pro-preview",
    description="Agent that answers questions using Google Search if RAG fails.",
    instruction="Use Google Search to look up real-time information and answer queries accurately.",
    tools=[google_search]
)

def google_search_answer(query):
    # NOTE: Assumes google_adk is installed and configured
    response = search_agent.run(query)
    return response.final_output
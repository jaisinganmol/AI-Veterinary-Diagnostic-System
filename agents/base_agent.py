# agents/base_agent.py
from anthropic import Anthropic
from typing import Optional, List, Dict
import config


class BaseAgent:
    """Base agent that all specialized agents inherit from"""

    def __init__(self, name: str, role: str, system_prompt: str, rag_retriever=None):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.rag_retriever = rag_retriever
        self.conversation_history = []

    def query(
            self,
            user_message: str,
            use_rag: bool = True,
            context: Optional[str] = None
    ) -> str:
        """Query Claude with optional RAG context"""

        # Build message with RAG context if requested
        if use_rag and self.rag_retriever and self.rag_retriever.initialized:
            if config.DEBUG:
                print(f"🔍 {self.name}: Retrieving knowledge...")
            rag_context = self.rag_retriever.retrieve(user_message)

            full_message = f"""Veterinary Knowledge Base:
{rag_context}

---

{f"Additional Context: {context}" if context else ""}

Question: {user_message}"""
        else:
            full_message = f"{context}\n\n{user_message}" if context else user_message

        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": full_message
        })

        if config.DEBUG:
            print(f"🤖 {self.name} is analyzing...")

        try:
            # Call Claude API
            # NOTE: Assumes 'config' module and its attributes (CLAUDE_MODEL, MAX_TOKENS, TEMPERATURE) exist
            response = self.client.messages.create(
                model=config.CLAUDE_MODEL,
                max_tokens=config.MAX_TOKENS,
                temperature=config.TEMPERATURE,
                system=self.system_prompt,
                messages=self.conversation_history
            )

            assistant_message = response.content[0].text

            # Add response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            return assistant_message

        except Exception as e:
            return f" Error in {self.name}: {str(e)}"

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
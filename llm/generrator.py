import os
from anthropic import Anthropic


class LLMAnswerGenerator:
    def __init__(self, model_name=None):
        self.model_name = model_name or os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def generate_answer(self, query, retrieved_docs):
        # Step 1: Prepare context
        context = "\n".join([doc["summary"] for doc in retrieved_docs])

        # Step 2: Construct prompt
        system_prompt = "You are a football assistant. Based on the provided match updates, answer the user's question accurately and concisely."
        user_prompt = f"""Match Data:
{context}

User Question: {query}"""

        # Step 3: Send to Anthropic Claude
        try:
            response = self.client.messages.create(
                model=self.model_name,
                max_tokens=1024,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            parts = [b.text for b in response.content if getattr(b, "type", None) == "text"]
            return "\n".join(parts).strip()
        except Exception as e:
            return f"Error: {e}"

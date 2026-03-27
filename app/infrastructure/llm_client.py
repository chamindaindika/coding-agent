from typing import List, Dict, Any
from openai import AsyncOpenAI

class LLMClient:

    def __init__(self):
        self.client = AsyncOpenAI()

    async def chat_completion(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]]):
        response = await self.client.chat.completions.create(
            model="gpt-4.1",
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.2
        )

        return response.choices[0].message

    async def create_embedding(self, text: str) -> List[float]:
        response = await self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        return response.data[0].embedding
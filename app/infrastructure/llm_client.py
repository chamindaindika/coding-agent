from typing import List
from openai import AsyncOpenAI

class LLMClient:

    def __init__(self):
        self.client = AsyncOpenAI()

    async def chat_completion(self, system: str, user: str):
        response = await self.client.chat.completions.create(
            model="gpt-4.1",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            temperature=0.2
        )

        return response.choices[0].message.content

    async def create_embedding(self, text: str) -> List[float]:
        response = await self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        return response.data[0].embedding
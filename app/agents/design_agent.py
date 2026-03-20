import json
from typing import Any, List
from app.schemas.design_schema import DesignResponse
from openai import AsyncOpenAI
from qdrant_client import QdrantClient

class DesignAgent:

    def __init__(self):
        self.llm_client = AsyncOpenAI()

        # Qdrant connection
        self.qdrant = QdrantClient(
            host="qdrant",  # docker service name or host
            port=6333
        )

        self.collection_name = "code_embeddings"

    async def design(self, title: str, description: str) -> DesignResponse:

        ticket_text = f"{title}\n{description}"
        embedding = await self.generate_embedding(ticket_text)
        contexts = self.search_relevant_context(embedding)
        context_text = "\n\n".join(contexts)

        prompt = f"""
You are a senior software architect analysing a JIRA task.

The following domain knowledge was retrieved from the system:

{context_text}

Use this information to understand the domain and bounded contexts.

Extract structured understanding from the ticket.

Return JSON with fields:
intent
bounded_context
requirements
domain_entities
domain_invariants
technical_constraints
search_queries

Search queries must be optimized for retrieving source code
from a semantic code search system.

Queries should reference likely code structures such as:

- domain entities
- services
- repositories
- use cases
- handlers
- controllers

Ticket Title:
{title}

Ticket Description:
{description}
"""
        llm_response = await self.call_llm(prompt)
        data: Any = json.loads(llm_response)

        return DesignResponse(**data)

    async def call_llm(self, prompt: str) -> str:

        response = await self.client.chat.completions.create(
            model="gpt-4.1",
            messages=[
                {"role": "system", "content": "You are a senior software architect."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        return response.choices[0].message.content

    async def generate_embedding(self, text: str) -> List[float]:

        response = await self.llm_client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        return response.data[0].embedding

    def search_relevant_context(self, embedding: List[float]) -> List[str]:

        search_result = self.qdrant.search(
            collection_name=self.collection_name,
            query_vector=embedding,
            limit=5
        )

        contexts = []

        for hit in search_result:
            payload = hit.payload

            if payload and "content" in payload:
                contexts.append(payload["content"])

        return contexts
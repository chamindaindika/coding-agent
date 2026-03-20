import json
from typing import Any, List
from app.schemas.deploy_schema import DeployResponse
from openai import AsyncOpenAI
from qdrant_client import QdrantClient


class DeployAgent:

    async def deploy(self, title: str, description: str) -> DeployResponse:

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

        return DeployResponse(**data)
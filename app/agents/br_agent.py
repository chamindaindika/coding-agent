import json
from typing import Any, List, Dict
from app.schemas.analysis_schema import AnalysisResponse
from app.prompts.prompt_loader import PromptLoader
from app.infrastructure.llm_client import LLMClient
from app.infrastructure.vector_db_client import VectorDbClient
from app.dependencies import get_settings
from app.exceptions.insufficient_input_exception import InsufficientInputException

class BrAgent:

    def __init__(self, llm_client: LLMClient, vector_db_client: VectorDbClient):
        self.llm_client = llm_client
        self.vector_db_client = vector_db_client
        self.settings = get_settings()

    async def analyse(self, title: str, description: str) -> AnalysisResponse:
        ticket_text = f"{title}\n{description}"
        embedding = await self.llm_client.create_embedding(ticket_text)
        context_result = await self.search_context(embedding)
        contexts = self.get_relevant_contexts(context_result)
        context_text = "\n\n".join(contexts)

        system_prompt = PromptLoader.load("br_system")

        template = PromptLoader.load("br_user")
        user_prompt = template.format(
            context_text=context_text,
            title=title,
            description=description,
            memory_context="",
            rules_context=""
        )

        llm_output = await self.llm_client.chat_completion(system_prompt, user_prompt)
        data: Any = json.loads(llm_output)

        input_score = self.calculate_input_score(title, description)
        context_score = self.calculate_context_score(context_result)
        output_score = self.calculate_output_score(data)

        confidence = (
            0.4 * input_score +
            0.3 * context_score +
            0.3 * output_score
        )

        is_sufficient = (
            input_score >= 0.5 and
            output_score >= 0.6
        )

        if not is_sufficient:
            raise InsufficientInputException(
                message="Task description is not enough to continue",
                confidence=confidence
            )

        data["confidence"] = confidence
        data["is_sufficient"] = is_sufficient

        return AnalysisResponse(**data)

    async def search_context(self, embedding: List[float]) -> Dict[str, Any]:
        return await self.vector_db_client.search(
            query_vector=embedding,
            top_k=5
        )

    def get_relevant_contexts(self, context_result: List[Dict]) -> List[str]:
        contexts = []
        for hit in context_result:
            payload = hit["payload"]

            if payload and "content" in payload:
                contexts.append(payload["content"])

        return contexts

    def calculate_input_score(self, title: str, description: str) -> float:
        score = 0.0

        if len(title) > 10:
            score += 0.3

        if len(description) > 50:
            score += 0.4

        if any(keyword in description.lower() for keyword in ["api", "endpoint", "service", "db"]):
            score += 0.3

        return min(score, 1.0)

    def calculate_context_score(self, context_result: List[Dict]) -> float:
        if not context_result:
            return 0.0

        avg_score = sum(r["score"] for r in context_result) / len(context_result)

        # normalize (assuming cosine similarity ~0–1)
        return min(avg_score, 1.0)

    def calculate_output_score(self, data: dict) -> float:
        score = 0.0

        if data["intent"]:
            score += 0.2

        if data["bounded_context"]:
            score += 0.2

        if len(data["requirements"]) >= 2:
            score += 0.2

        if len(data["domain_aggregates"]) >= 2:
            score += 0.1

        if len(data["technical_constraints"]) >= 3:
            score += 0.1

        if len(data["search_queries"]) >= 4:
            score += 0.2

        return min(score, 1.0)
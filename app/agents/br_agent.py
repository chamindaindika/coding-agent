import json
from typing import Any, List, Dict
from app.schemas.analysis_schema import AnalysisResponse
from app.prompts.prompt_loader import PromptLoader
from app.infrastructure.llm_client import LLMClient
from app.exceptions.insufficient_input_exception import InsufficientInputException
from app.skills.tool_definitions import get_tools_definitions
from app.skills.skill_registry import SkillRegistry

class BrAgent:

    def __init__(self, skill_registry: SkillRegistry, llm_client: LLMClient):
        self.llm_client = llm_client
        self.skill_registry = skill_registry

    async def analyse(self, title: str, description: str) -> AnalysisResponse:
        system_prompt = PromptLoader.load("br_system")
#         rules_context = await rules_service.get_rules()

        template = PromptLoader.load("br_user")
        user_prompt = template.format(
            title=title,
            description=description,
            rules_context=""
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        tools = get_tools_definitions(self.skill_registry)

        for _ in range(5):
            msg = await self.llm_client.chat_completion(messages, tools)
            print(f"[CHAT MESSAGE] {msg})")

            if msg.tool_calls:
                for tool_call in msg.tool_calls:
                    name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)

                    result = await self.skill_registry.execute(name, args)

                    print(f"[TOOL CALL] {name}({args}) | result{result}")

                    messages.append(msg)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })

                continue

        data: Any = json.loads(msg.content)

        input_score = self.calculate_input_score(title, description)
        output_score = self.calculate_output_score(data)

        confidence = (
            0.4 * input_score +
            0.6 * output_score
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
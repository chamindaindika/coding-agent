from typing import Dict, Any, Callable

class SkillRegistry:

    def __init__(self, llm_client, vector_db_client):
        self.llm_client = llm_client
        self.vector_db_client = vector_db_client

        self.skills: Dict[str, Callable] = {
            "search_codebase": self.search_codebase,
#             "fetch_related_tasks": self.fetch_related_tasks,
#             "retrieve_rule_set": self.retrieve_rule_set
        }

    async def execute(self, name: str, args: Dict[str, Any]):
        if name not in self.skills:
            raise ValueError(f"Unknown skill: {name}")

        return await self.skills[name](**args)

    async def search_codebase(self, query: str):
        """
        Search the codebase using semantic similarity.

        Use this tool when you need to:
        - Find relevant domain models, services, repositories, or controllers
        - Understand how a feature is currently implemented
        - Identify existing validation logic or patterns

        Args:
            query (str): A semantic search query describing the code you want to find.
                         Example: "AnnualEventOccurrence service validation logic"

        Returns:
            list: Top matching code snippets or documents with similarity scores.

        IMPORTANT:
            The query SHOULD already include task title + description context.
        """

        embedding = await self.llm_client.create_embedding(query)
        return await self.vector_db_client.search(
            query_vector=embedding,
            top_k=5
        )

    async def fetch_related_tasks(self, query: str):
        """
        Retrieve similar or related past tasks from task history.

        Use this tool when you need to:
        - Learn from previously implemented features
        - Avoid duplicating logic or mistakes
        - Improve search query generation using historical context

        Args:
            query (str): A description of the current task or feature.
                         Example: "annual event occurrence creation endpoint"

        Returns:
            list: A list of related tasks with similarity scores and brief summaries.
        """

        # stub (you can connect Jira later)
        return [{"task": "similar task example", "score": 0.8}]

    async def retrieve_rule_set(self, domain: str):
        """
        Retrieve domain-specific business rules and validation constraints.

        Use this tool when you need to:
        - Enforce domain invariants
        - Understand validation rules
        - Avoid violating business constraints

        Args:
            domain (str): The domain or bounded context name.
                          Example: "annual events"

        Returns:
            dict: A set of domain rules, constraints, and validation requirements.
        """

        # stub (could be DB/config)
        return {"rules": ["validate input", "check constraints"]}
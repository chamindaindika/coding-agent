from openai import AsyncOpenAI
from qdrant_client import QdrantClient
from app.core.config import Settings
from app.schemas.agent_schema import AgentRequest
from app.schemas.analysis_schema import AnalysisResponse
from app.agents.br_agent import BrAgent
from app.infrastructure.llm_client import LLMClient
from app.infrastructure.vector_db_client import VectorDbClient
# from app.agents.design_agent import DesignAgent
# from app.agents.dev_agent import DevAgent
# from app.agents.review_agent import ReviewAgent
# from app.agents.qa_agent import QaAgent
# from app.agents.deploy_agent import DeployAgent

import logging
import sys
logger = logging.getLogger(__name__)

class Orchestrator:

    def __init__(self, llm_client: LLMClient, vector_db_client: VectorDbClient):
        self.llm_client = llm_client
        self.vector_db_client = vector_db_client

        self.br_agent = BrAgent(self.llm_client, self.vector_db_client)
#         self.design_agent = DesignAgent()
#         self.dev_agent = DevAgent()
#         self.review_agent = ReviewAgent()
#         self.qa_agent = QaAgent()
#         self.deploy_agent = DeployAgent()

    async def process(self, request: AgentRequest) -> AnalysisResponse:
        br_response = await self.br_agent.analyse(request.title, request.description)

        return br_response

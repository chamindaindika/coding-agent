from fastapi import APIRouter, Depends, HTTPException
from app.agents.br_agent import BrAgent
from app.dependencies import (
    get_llm_client,
    get_settings,
    get_skill_registry,
)
from app.exceptions.insufficient_input_exception import InsufficientInputException
from app.orchestrator import Orchestrator
from app.schemas.agent_schema import AgentRequest, AgentResponse
from app.schemas.analysis_schema import AnalysisResponse

router = APIRouter()

@router.post("/agent", response_model=AnalysisResponse)
async def run_agent(
    request: AgentRequest,
    skill_registry = Depends(get_skill_registry),
    llm_client = Depends(get_llm_client)
):
    try:
        return await Orchestrator(
            skill_registry,
            llm_client
        ).process(request)
    except InsufficientInputException as e:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "INSUFFICIENT_INPUT",
                "message": e.message,
                "confidence": e.confidence
            }
        )

@router.get("/embedding", response_model=AgentResponse)
async def get_embedding(request: AgentRequest):
    result = await BrAgent().analyse(request.prompt)
    raise HTTPException(status_code=500, detail="Something went wrong")
    return AgentResponse(result=result)

@router.post("/embedding", response_model=AgentResponse)
async def create_embedding(request: AgentRequest):
    result = await BrAgent().analyse(request.prompt)
    return AgentResponse(result=result)
"""FastAPI application for Flood Risk Information Assistant."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.agents.workflow import workflow
from backend.config import settings
from backend.rag.retriever import retriever
from backend.services.risk_score import calculate_risk_score

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"

app = FastAPI(
    title="Flood Risk Information Assistant",
    description="AI-powered flood risk information and early preparedness assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: str = Field(default="English", pattern="^(English|Hindi|Gujarati)$")


class ChatResponse(BaseModel):
    response: str
    sources: list[str]
    checklist: list[str]
    agent_trace: list[str]


class RiskScoreRequest(BaseModel):
    area_name: str = Field(..., min_length=1)
    distance_from_river: str = Field(
        ..., pattern="^(very_close|close|moderate|far)$"
    )
    rainfall_level: str = Field(
        ..., pattern="^(heavy|moderate|light|none)$"
    )
    drainage_condition: str = Field(
        ..., pattern="^(poor|average|good)$"
    )
    elevation: str = Field(
        default="flat", pattern="^(low_lying|flat|elevated)$"
    )


class RiskScoreResponse(BaseModel):
    area_name: str
    score: int
    risk_level: str
    recommendations: list[str]
    factors: dict[str, str]


@app.on_event("startup")
async def startup_event() -> None:
    count = retriever.index_documents()
    print(f"Indexed {count} knowledge base chunks")


@app.get("/api/health")
async def health() -> dict:
    return {
        "status": "healthy",
        "granite_enabled": settings.granite_enabled,
        "knowledge_chunks": retriever._collection.count(),
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    result = await workflow.process(request.message, request.language)
    return ChatResponse(
        response=result.response,
        sources=result.sources,
        checklist=result.checklist,
        agent_trace=result.agent_trace,
    )


@app.post("/api/risk-score", response_model=RiskScoreResponse)
async def risk_score(request: RiskScoreRequest) -> RiskScoreResponse:
    result = calculate_risk_score(
        area_name=request.area_name,
        distance_from_river=request.distance_from_river,
        rainfall_level=request.rainfall_level,
        drainage_condition=request.drainage_condition,
        elevation=request.elevation,
    )
    return RiskScoreResponse(
        area_name=request.area_name,
        score=result.score,
        risk_level=result.risk_level,
        recommendations=result.recommendations,
        factors=result.factors,
    )


@app.get("/api/checklist")
async def default_checklist() -> dict:
    _, items = workflow.checklist_agent.run("emergency preparedness checklist", [])
    return {"items": items}


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
async def serve_frontend() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")

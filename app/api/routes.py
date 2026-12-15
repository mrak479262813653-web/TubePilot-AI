

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.brains.primary import PrimaryBrain
from app.brains.secondary import SecondaryBrain
from app.brains.supervisor import BrainSupervisor
from app.storage.memory import MemoryStore
from app.agents.niche_discovery import NicheDiscoveryAgent
from app.agents.trend_research import TrendResearchAgent

router = APIRouter(prefix="/api", tags=["TubePilot"])

memory = MemoryStore()
secondary = SecondaryBrain(memory)
primary = PrimaryBrain(memory, secondary)
supervisor = BrainSupervisor(primary, secondary, memory)

niche_agent = NicheDiscoveryAgent()
trend_agent = TrendResearchAgent()


class TaskRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    details: str = Field(default="", max_length=5000)


class NicheRequest(BaseModel):
    niche: str = Field(min_length=2, max_length=150)
    demand: int = Field(ge=0, le=100)
    competition: int = Field(ge=0, le=100)
    monetization: int = Field(ge=0, le=100)
    content_potential: int = Field(ge=0, le=100)


class NicheDiscoveryRequest(BaseModel):
    language: str = "Hinglish"
    count: int = Field(default=10, ge=1, le=20)


class TrendResearchRequest(BaseModel):
    region_code: str = Field(default="IN", min_length=2, max_length=2)
    max_results: int = Field(default=25, ge=1, le=50)
    category_id: str | None = None


@router.get("/status")
def system_status():
    return supervisor.status()


@router.post("/tasks")
def create_task(request: TaskRequest):
    try:
        return supervisor.run_task(request.title, request.details)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/memory/recent")
def recent_memory(limit: int = 20):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 100")
    return {"items": memory.recent_events(limit)}


@router.get("/tasks")
def recent_tasks(limit: int = 20):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 100")
    return {"items": memory.recent_tasks(limit)}


@router.post("/recovery")
def recover_primary_context():
    try:
        return supervisor.recover_primary_context()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/failover/simulate")
def simulate_failover():
    try:
        return supervisor.simulate_primary_failure()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/niches/analyze")
def analyze_niche(request: NicheRequest):
    try:
        return niche_agent.analyze_niche(**request.model_dump())
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/niches/discover")
def discover_niches(request: NicheDiscoveryRequest):
    try:
        return niche_agent.discover_niches(
            language=request.language,
            count=request.count
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/niches/rank")
def rank_niches(request: NicheDiscoveryRequest):
    try:
        return niche_agent.rank_discovered_niches(
            count=request.count,
            language=request.language
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/trends/research")
def research_trends(request: TrendResearchRequest):
    try:
        return trend_agent.research_trends(
            region_code=request.region_code,
            max_results=request.max_results,
            category_id=request.category_id
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))

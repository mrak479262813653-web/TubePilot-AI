
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.brains.primary import PrimaryBrain
from app.brains.secondary import SecondaryBrain
from app.brains.supervisor import BrainSupervisor
from app.storage.memory import MemoryStore

router = APIRouter(prefix="/api", tags=["TubePilot"])
memory = MemoryStore()
secondary = SecondaryBrain(memory)
primary = PrimaryBrain(memory, secondary)
supervisor = BrainSupervisor(primary, secondary, memory)


class TaskRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    details: str = Field(default="", max_length=5000)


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

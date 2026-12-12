from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router

app = FastAPI(
    title="TubePilot AI",
    description="Autonomous YouTube growth platform — brain architecture foundation",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "service": "tubepilot-api",
        "version": "0.2.0",
        "message": "TubePilot AI brain architecture is online",
    }


@app.get("/health")
def health():
    return {"ok": True, "service": "tubepilot-api", "version": "0.2.0"}

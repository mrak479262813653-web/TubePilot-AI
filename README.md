# TubePilot AI v0.2 — Brain Architecture

## Included
- Primary Brain: accepts and coordinates tasks.
- Secondary Brain: provides recovery context and backup advice.
- Brain Supervisor: checks brain status and coordinates recovery.
- Permanent Memory: SQLite-backed task and event storage.

## Run (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload
```

Open:
- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/docs

## First test
POST `/api/tasks` with:
```json
{"title":"Research profitable YouTube niches","details":"Find and score promising Hindi + English channel niches"}
```

Then open GET `/api/status` and GET `/api/memory/recent`.

Database is created automatically at `data/tubepilot.db`.
This is a local foundation, not yet connected to an external LLM or YouTube account.

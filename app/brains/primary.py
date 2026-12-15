
import requests
from datetime import datetime, timezone


class PrimaryBrain:
    """Main AI coordinator powered by local Ollama."""

    def __init__(self, memory, secondary):
        self.memory = memory
        self.secondary = secondary
        self.state = "online"
        self.model = "qwen2.5:7b"
        self.ollama_url = "http://localhost:11434/api/generate"

    def run_task(self, title: str, details: str = ""):
        task_id = self.memory.create_task(title, details)

        self.memory.add_event(
            "primary",
            "task_started",
            {"task_id": task_id, "title": title},
        )

        prompt = f"""
You are TubePilot AI, an expert YouTube automation assistant.
Always respond in simple Hinglish (Hindi written in Roman script).
Help with YouTube niche research, video ideas, scripts and growth.

Task: {title}
Details: {details}

Give a practical and useful response.
"""

        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=180,
            )
            response.raise_for_status()
            result_text = response.json()["response"].strip()

        except requests.RequestException as exc:
            self.memory.update_task(task_id, "failed", str(exc))
            self.memory.add_event(
                "primary",
                "ollama_error",
                {"task_id": task_id, "error": str(exc)},
            )
            raise RuntimeError(f"Ollama connection failed: {exc}") from exc

        result = {
            "task_id": task_id,
            "title": title,
            "status": "completed",
            "assigned_to": "primary",
            "ai_response": result_text,
            "model": self.model,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        self.memory.update_task(task_id, "completed", result_text)
        self.memory.add_event("primary", "task_completed", result)

        return result

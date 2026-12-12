from datetime import datetime, timezone


class PrimaryBrain:
    """Main coordinator. LLM reasoning will be plugged in later."""

    def __init__(self, memory, secondary):
        self.memory = memory
        self.secondary = secondary
        self.state = "online"

    def run_task(self, title: str, details: str = ""):
        task_id = self.memory.create_task(title, details)
        self.memory.add_event(
            "primary",
            "task_started",
            {"task_id": task_id, "title": title},
        )

        # For now this is a safe orchestration skeleton, not an AI-generated result.
        result = {
            "task_id": task_id,
            "title": title,
            "status": "accepted",
            "assigned_to": "primary",
            "message": "Task saved. AI reasoning and specialist agents will be connected in a later phase.",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.memory.update_task(task_id, "accepted", result["message"])
        self.memory.add_event("primary", "task_accepted", result)
        return result

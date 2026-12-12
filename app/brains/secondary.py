
from datetime import datetime, timezone


class SecondaryBrain:
    """Backup brain. Recovers context and accepts tasks during failover."""

    def __init__(self, memory):
        self.memory = memory
        self.state = "standby"

    def recover_context(self):
        tasks = self.memory.recent_tasks(10)
        events = self.memory.recent_events(20)

        context = {
            "recent_tasks": tasks,
            "recent_events": events,
            "recovered_from": "permanent_memory",
        }

        self.memory.add_event(
            "secondary",
            "context_recovered",
            {"task_count": len(tasks), "event_count": len(events)},
        )
        return context

    def run_task(self, title: str, details: str = ""):
        task_id = self.memory.create_task(title, details)

        self.memory.add_event(
            "secondary",
            "task_started",
            {"task_id": task_id, "title": title},
        )

        result = {
            "task_id": task_id,
            "title": title,
            "status": "accepted",
            "assigned_to": "secondary",
            "message": "Task accepted by Secondary Brain during Primary Brain failover. AI processing will be connected later.",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        self.memory.update_task(task_id, "accepted", result["message"])

        self.memory.add_event(
            "secondary",
            "task_accepted",
            result,
        )

        return result

    def advise(self):
        context = self.recover_context()
        return {
            "status": "ready",
            "advice": "Use the saved task and event history to restore the workflow.",
            "context": context,
        }

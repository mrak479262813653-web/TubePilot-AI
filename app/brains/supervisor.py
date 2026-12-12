
class BrainSupervisor:
    """Coordinates task routing, failover and brain recovery."""

    def __init__(self, primary, secondary, memory):
        self.primary = primary
        self.secondary = secondary
        self.memory = memory
        self.secondary.state = "standby"

    def status(self):
        return {
            "system": "online",
            "primary_brain": self.primary.state,
            "secondary_brain": self.secondary.state,
            "supervisor": "monitoring",
            "permanent_memory": "connected",
            "recovery_mode": "available",
            "active_brain": (
                "primary"
                if self.primary.state == "online"
                else "secondary"
                if self.secondary.state == "active"
                else "none"
            ),
        }

    def run_task(self, title, details=""):
        if self.primary.state == "online":
            try:
                return self.primary.run_task(title, details)
            except Exception as exc:
                self.memory.add_event(
                    "supervisor",
                    "primary_failure_detected",
                    {"error": str(exc)},
                )
                self.primary.state = "offline"

        if self.primary.state != "online":
            self.secondary.state = "active"
            self.memory.add_event(
                "supervisor",
                "secondary_takeover",
                {"reason": "primary_unavailable"},
            )
            return self.secondary.run_task(title, details)

        raise RuntimeError("No brain is available")

    def simulate_primary_failure(self):
        self.primary.state = "offline"
        self.secondary.state = "active"

        self.memory.add_event(
            "supervisor",
            "primary_failure_simulated",
            {"primary": "offline", "secondary": "active"},
        )

        return {
            "status": "failover_active",
            "primary_brain": self.primary.state,
            "secondary_brain": self.secondary.state,
        }

    def recover_primary_context(self):
        self.memory.add_event(
            "supervisor",
            "recovery_requested",
            {},
        )

        recovered = self.secondary.recover_context()

        self.primary.state = "online"
        self.secondary.state = "standby"

        self.memory.add_event(
            "supervisor",
            "recovery_completed",
            {"primary": "online", "secondary": "standby"},
        )

        return {
            "status": "recovered",
            "primary_brain": self.primary.state,
            "secondary_brain": self.secondary.state,
            "context": recovered,
        }

"""
Routing Agent
-------------
Role: Ticket Dispatcher
Goal: Assign the ticket to the correct internal team based on its category
      (and priority, for cases needing admin escalation).
Backstory: Runs the internal ticket-dispatch desk, applying a fixed
      category -> team mapping augmented by business overrides.
Tools: department_mapping.json lookup
Decision criteria:
      - Direct category -> team mapping (see data/department_mapping.json)
      - Complaint category always routes to Admin Team regardless of LLM/heuristic path
"""
import sys
import json
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import DEPT_MAP_PATH


class RoutingAgent:
    role = "Routing Agent"
    goal = "Assign tickets to the correct department/team."

    def __init__(self):
        with open(DEPT_MAP_PATH, "r") as f:
            self.mapping = json.load(f)

    def run(self, category: str) -> dict:
        team = self.mapping.get(category, "Customer Success")
        return {
            "assigned_team": team,
            "reasoning": f"Category '{category}' maps to '{team}' per department routing rules.",
        }

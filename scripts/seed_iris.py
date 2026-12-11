"""
Publishes what the shopping assistant knows how to do, from backend/modules/ai:

  - intent_router/intents.json goes to the Intent Router: what each message can be about, and who deals with it;
  - agent_playbooks/faqs/ goes to Agent Playbooks as approved answers (returns, refunds, delivery and so on);
  - agent_playbooks/skills/ goes to Agent Playbooks as procedures (how to compare products, how to handle a return).

Safe to run again: an intent is replaced by the one with the same name, and the FAQs and Skills are compared with what
the Playbook already has, so only what you changed is published again.

    uv run python scripts/seed_iris.py
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv
from redis_iris.intent_router import IntentRouter

load_dotenv()

AI_DIRECTORY = Path(__file__).parent.parent / "backend" / "modules" / "ai"


def seed_intents() -> bool:
    intents = json.loads((AI_DIRECTORY / "intent_router" / "intents.json").read_text())["intents"]
    try:
        created = IntentRouter.from_env().define_many(intents)
    except Exception as error:
        print(f"✗ Intent Router: {error}")
        return False
    print(f"✓ Intent Router: {len(created)} intents ({', '.join(intent.name for intent in created)})")
    return True


def seed_playbook(kind: str, label: str) -> bool:
    """Publish a folder of FAQs or Skills with the iris command line tool, which comes with the redis-iris package."""

    command = [sys.executable, "-m", "redis_iris", "agent-playbooks", kind, "sync", str(AI_DIRECTORY / "agent_playbooks" / kind), "--publish", "changed"]
    result = subprocess.run(command, env=os.environ, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"✗ Agent Playbooks, {label}:\n{result.stdout}{result.stderr}")
        return False
    print(f"✓ Agent Playbooks, {label}:\n{result.stdout.strip()}")
    return True


def main() -> int:
    results = [seed_intents(), seed_playbook("faqs", "FAQs"), seed_playbook("skills", "Skills")]
    return 0 if all(results) else 1


sys.exit(main())

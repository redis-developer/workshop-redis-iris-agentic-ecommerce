"""
Publishes the shop's intents to the Intent Router, from backend/modules/ai/intent_router/intents.json.
An intent says what a message can be about, and who deals with it.

Safe to run again: an intent is replaced by the one with the same name.

    uv run python scripts/seed_intents.py
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from redis_iris.intent_router import IntentRouter

load_dotenv()

INTENTS_FILE = Path(__file__).parent.parent / "backend" / "modules" / "ai" / "intent_router" / "intents.json"


def main() -> int:
    """Read the intents from the file and publish them. Returns 0 if it worked and 1 if not, to use as the exit code."""

    intents = json.loads(INTENTS_FILE.read_text())["intents"]

    try:
        created = IntentRouter.from_env().define_many(intents)
    except Exception as error:
        print(f"✗ Intent Router: {error}")
        return 1

    names = ", ".join(intent.name for intent in created)
    print(f"✓ Intent Router: {len(created)} intents ({names})")
    return 0


sys.exit(main())

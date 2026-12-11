"""
Shared by seed_faqs.py and seed_skills.py: publishes a folder of Agent Playbooks content.
"""

import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PLAYBOOKS_DIRECTORY = Path(__file__).parent.parent / "backend" / "modules" / "ai" / "agent_playbooks"


def publish_folder(kind: str, label: str) -> int:
    """
    Publish the folder `kind` ("faqs" or "skills") with the iris command line tool, which comes with the redis-iris package.
    Only what changed since the last run is published. Returns 0 if it worked and 1 if not, to use as the exit code.
    """

    folder = PLAYBOOKS_DIRECTORY / kind
    command = [sys.executable, "-m", "redis_iris", "agent-playbooks", kind, "sync", str(folder), "--publish", "changed"]
    result = subprocess.run(command, env=os.environ, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"✗ Agent Playbooks, {label}:\n{result.stdout}{result.stderr}")
        return 1

    print(f"✓ Agent Playbooks, {label}:\n{result.stdout.strip()}")
    return 0

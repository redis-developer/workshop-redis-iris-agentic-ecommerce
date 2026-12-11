"""
Publishes the shop's FAQs to Agent Playbooks, from backend/modules/ai/agent_playbooks/faqs/.
These are the approved answers: returns, refunds, delivery and so on.

Safe to run again: the FAQs are compared with what the Playbook already has, so only what you changed is published again.

    uv run python scripts/seed_faqs.py
"""

import sys

from _playbooks import publish_folder

sys.exit(publish_folder("faqs", "FAQs"))

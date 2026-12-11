"""
Prints every tool your Context Gateway has, with the arguments each one takes. Use it to see what the Gateway made from your data
model, and to choose which tools the assistant may use.

    uv run python scripts/print_gateway_tools.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))  # so this file can import `backend` when it is run directly

from backend.modules.ai.context_gateway.tools import print_gateway_tools  # noqa: E402

print_gateway_tools()

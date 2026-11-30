"""Fault injection used by the demo environment's simulator.

When FAULT_INJECTION_FILE points to a file containing a unix timestamp in the
future, every /api request fails with 500 until that time.
"""

import os
import time
from pathlib import Path


def error_spike_active() -> bool:
    path = os.environ.get("FAULT_INJECTION_FILE")
    if not path:
        return False
    try:
        expires_at = float(Path(path).read_text().strip())
    except (OSError, ValueError):
        return False
    return time.time() < expires_at

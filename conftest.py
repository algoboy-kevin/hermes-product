"""Make the plugin's top-level modules importable from tests.

The plugin's modules are loaded by Hermes via relative imports; plain pytest needs
the repo root on sys.path. Only the david client and the read-only dashboard routes
remain, so no store fixture or HERMES_HOME guard is needed here.
"""

from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

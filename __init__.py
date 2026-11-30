"""product — the desktop page over a project's product model.

This plugin is a surface for a person, not an LLM tool surface and not a CLI.
``david`` owns the product files and every product verb; this plugin serves the
desktop page through ``dashboard/plugin_api.py``, which reads ``david ... --json``
on each request and holds no product state between reads.

The Python entry point therefore registers nothing: no CLI commands, no tools,
no skill, no prompt section and no hooks. The page is discovered from
``desktop/plugin.js`` and the dashboard manifest, not from ``register(ctx)``.
No network, no credentials; ``register(ctx)`` must never raise.
"""

from __future__ import annotations


def register(ctx) -> None:
    """Register nothing — see the module docstring. Never raises."""
    return None

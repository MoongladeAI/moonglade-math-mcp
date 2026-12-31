"""
Moonglade Deterministic Math MCP - Dynamic Domain Plugin Loader
Automatically discovers and registers all domain extension plugins in `plugins/`.
Each plugin directory may expose `pack.py` or `plugin.py` with `register_pack(registry)`.
"""

import importlib
import os
from typing import List
from mcp_math_engine.registry import MathRegistry


def discover_and_register_plugins(registry: MathRegistry) -> List[str]:
    """Scans the `plugins/` directory and registers all discovered domain packs."""
    plugins_dir = os.path.dirname(os.path.abspath(__file__))
    loaded_plugins: List[str] = []

    for entry in sorted(os.listdir(plugins_dir)):
        plugin_path = os.path.join(plugins_dir, entry)
        if not os.path.isdir(plugin_path) or entry.startswith("_") or entry.startswith("."):
            continue

        for mod_name in ("pack", "plugin"):
            candidate_file = os.path.join(plugin_path, f"{mod_name}.py")
            if os.path.exists(candidate_file):
                module = importlib.import_module(f"plugins.{entry}.{mod_name}")
                if hasattr(module, "register_pack"):
                    module.register_pack(registry)
                    loaded_plugins.append(entry)
                elif hasattr(module, "register_plugin"):
                    module.register_plugin(registry)
                    loaded_plugins.append(entry)
                break

    return loaded_plugins

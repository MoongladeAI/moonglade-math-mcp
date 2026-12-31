"""Load SymPy on first use. It is about 90% of the memory a running server needs."""
import importlib
from typing import Any


class LazyModule:
    """Stand-in that imports the real module the first time one of its attributes is read."""

    def __init__(self, name: str):
        self._name = name

    def __getattr__(self, attribute: str) -> Any:
        return getattr(importlib.import_module(self._name), attribute)


sympy = LazyModule("sympy")

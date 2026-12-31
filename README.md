# Moonglade Deterministic Math MCP (`moonglade-math-mcp` v1.1.2)

[![PyPI version](https://img.shields.io/pypi/v/mg-math-mcp.svg)](https://pypi.org/project/mg-math-mcp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[![M8ven Score](https://m8ven.ai/badge/mcp/moongladeai/moonglade-math-mcp)](https://m8ven.ai/mcp/moongladeai/moonglade-math-mcp?s=readme)

Zero-hallucination symbolic and fixed-point mathematical execution engine exposed via the **Model Context Protocol (MCP)**. Every calculation traverses a deterministic priority hierarchy (`Plugin Submodule → Domain → Basic Math`) and emits a cryptographic `MathProof` receipt containing the exact result, step-by-step execution trace, rounding mode (`ROUND_HALF_EVEN`), and SHA-256 verification digest.

Install via pip:
```sh
pip install mg-math-mcp
```

### What's New in v1.1.2
* **Installs from source**: The five reference domain packs in `plugins/` are now in this repository under MIT, so a plain clone imports and tests cleanly.
* **Correct version report**: The MCP server now reports the package version.

### What's New in v1.1.0
* **Lean 4 Formal Proof Verification**: Modular `lean_proofs` extension with strict lexical guards, sandbox execution, and `proof_sha256` attestation receipts.
* **Native Protocol Handshake**: Full JSON-RPC 2.0 `initialize` and `notifications/initialized` lifecycle support with client capability negotiation.
* **Enhanced Tool Discovery Hints**: Structured schema hints guiding agent LLMs to select exact arithmetic, polynomial roots, or calculus operations.
* **M8ven Provenance Integration**: Direct compatibility with Moonglade Provenance notary sidecars.

## Repository Architecture

```text
moonglade-math-mcp/
├── pyproject.toml
├── README.md
├── mcp_math_engine/          # Core Hierarchical Engine & MCP JSON-RPC Server
│   ├── core.py               # MathProof receipt & 35-digit Decimal context
│   ├── registry.py           # Priority-cascading namespace dispatcher
│   ├── server.py             # Stdio MCP server (calculate & list_math_hierarchy)
│   └── modules/              # Built-in foundational tiers
│       ├── basic_math.py     # Rational arithmetic, algebra, geometry, statistics
│       ├── scientific_math.py# Symbolic calculus (SymPy), matrices, SI constants
│       └── financial_math.py # Fixed-point TVM, compound interest, base EMI
├── plugins/                  # Auto-discovered Domain Extension Plugins
│   ├── __init__.py           # Dynamic plugin loader (discover_and_register_plugins)
│   ├── banking_adjudication/ # Epoch-governed retail mortgage & covenant underwriting
│   ├── building_energy/      # Municipal energy consumption & BIM budget rates
│   ├── energy_grid/          # Grid load, storage & renewable dispatch
│   ├── municipal_spatial/    # Spatial density & parcel calculations
│   └── transit_mobility/     # Fleet headway, capacity & mobility metrics
└── tests/                    # Automated Verification Suite
```

## Creating a Domain Extension Plugin

Drop a new folder inside `plugins/<your_plugin>/` with a `pack.py` (or `plugin.py`) defining `register_pack(registry: MathRegistry)`:

```python
from mcp_math_engine.core import MathProof, to_decimal
from mcp_math_engine.registry import MathRegistry

def register_pack(registry: MathRegistry):
    registry.register_module("custom.domain", priority=100, parent="basic", description="Custom domain formulas")
    registry.register_operation("my_formula", "custom.domain", my_handler)
```

All plugins in `plugins/` are automatically discovered and registered on engine startup.


---

## Open Source vs. Commercial

- **Open Source Core (`MIT`):** The `mg-math-mcp` engine, `MathProof` receipts, optional `lean_proofs` module, and v1.0.1 reference plugin examples are licensed under [LICENSE](LICENSE).
- **Commercial Domain Packs:** Maintained, compliance-grade Enterprise Domain Packs, `epoch_policy` updates, and SLA-backed RFC 3161/KMS anchoring require a commercial license—see [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md).
- **Trademarks:** **Moonglade™**, **Moonglade Provenance™**, and **Moonglade Verified™** are trademarks of Moonglade Inc.—see [TRADEMARKS.md](TRADEMARKS.md).

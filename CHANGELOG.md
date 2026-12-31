# Changelog

## Next (unreleased)
- SymPy now loads on first symbolic calculation instead of at startup. Fixed-point financial operations and the domain packs never load it. The first symbolic call pays the import once.

## 1.1.2 (unreleased)
- Added `plugins/` (the five reference domain packs) to the public repository under MIT. They already shipped in the PyPI package; without them a source clone failed on import.
- The MCP `serverInfo` version now matches the package. 1.1.1 reported 1.1.0.
- Safety hints now appear only under `annotations`, as the MCP specification defines and as PyPI 1.1.1 already did.
- CI installs `pytest` and runs the full suite.
- **Receipts:** `polygon_area_shoelace`, `bounding_box_containment`, `schedule_active_trips` and `sector_share_comparison` now record what they were given. Earlier receipts held only counts or names, so different polygons, point sets or trip sets could share a `proof_hash`. Large point and trip collections are recorded by SHA-256.
- **Precision:** circle calculations use pi to 50 digits and a decimal square root, and the building and spatial packs no longer round through a binary float. Results previously differed from the true value from the 17th digit, and some amounts on a half cent rounded the wrong way.
- Every operation runs in a fixed 35-digit decimal context, so results no longer depend on the calling thread.
- `proof_hash` values for the spatial, building and transit operations changed here differ from those issued by 1.1.1.

## 1.1.1 (2026-12-17)
- **Security:** Fixed a SymPy `parse_expr` sandbox escape (`Symbol.__new__.__globals__` → `__import__`) in `basic_math` and `scientific_math` by enforcing an AST allow-list prior to evaluation. Privately reported by **Zackary Loevseth** ([@ZackaryLoevseth](https://github.com/ZackaryLoevseth)).
- Added `SECURITY.md` with private disclosure instructions.

## 1.1.0 (2026-11-29)
- **Competition-Tested & Refined**: Battle-tested across Zindi GenAI for Good competition multi-domain calculation benchmarks (financial underwriting, building energy, municipal transit, spatial parcels).
- **Formal Verification Tier (`lean_proofs.py`)**: Added Lean 4 mathematical proof validation harness with strict lexical guards rejecting `sorry`, `admit`, `unsafe`, and axiomatic bypasses.
- **MCP Tool Annotations & Host Safety**: Added official MCP behavioral hints (`readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`, `openWorldHint: false`) to both `calculate` and `list_hierarchy` tools, preventing host confirmation popups and meeting OpenAI and Anthropic MCP registry requirements.
- **Telemetry & Deterministic LRU Cache**: Added JSONL execution duration logging and an `OrderedDict` 2048-entry LRU cache for sub-millisecond repeated deterministic evaluations.
- **Hook Deployment Scripting (`hooks.py`)**: Automatic installation and injection of project-scoped `.moonglade-math-rule.md` for AI coding agents.
- **Test Suite Expansion**: Added comprehensive test coverage for `list_hierarchy`, Lean verification, and MCP hooks (`14/14` pytest suite passing).
- **Security & M8ven Trust Verification**: Integrated verified M8ven trust index badge in README.

## 1.0.1 (2026-11-24)
- Replaced raw `sp.sympify()` with restricted `parse_expr()` in `basic_math.py` and `scientific_math.py` (no builtins / no `eval` RCE).
- Added strict input validation in `plugins/banking_adjudication/engine.py` rejecting non-positive loan, property value, tenor, or income inputs and negative rates/taxes/debts.
- Added root `MIT` `LICENSE`.
- Verified `9/9` pytest suite passing.

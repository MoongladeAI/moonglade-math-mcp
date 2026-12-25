# Onboarding Guide (Human Users & AI Agents)

This guide covers safe setup and deterministic verification for **`moonglade-math-mcp`** (`mg-math-mcp`).

## 1. Human User Onboarding

### Install & Verify Locally
```bash
pip install -e .
pytest
```

### Run the MCP Server
```bash
mg-math-mcp
```

- All symbolic and fixed-point calculations run locally and emit deterministic **`MathProof` SHA-256 receipts**.
- Keep verification keys / signing configs (if pairing with `moonglade-provenance` or `mg-keybroker`) outside the repository and cloud-synced scratch folders.

## 2. AI Agent Onboarding
- **Use deterministic execution:** Delegate symbolic, algebraic, and fixed-point calculations to `mg-math-mcp` rather than estimating mentally.
- **Preserve receipts:** Surface the exact `MathProof` SHA-256 receipt alongside computed results whenever auditing or chaining downstream provenance proofs.
- **Zero secret handling:** Never read, print, or transmit private keys or `.env` files.

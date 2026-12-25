# AGENTS.md — `moonglade-math-mcp` (`mg-math-mcp`)

Operational instructions for AI coding and verification agents working in this repository.

## Key Docs
- Overview: `README.md`
- Onboarding: `docs/ONBOARDING.md`
- Security Policy: `SECURITY.md`
- Contribution Rules: `CONTRIBUTING.md`

## Build & Verify
```bash
pip install -e .
pytest
```

## Non-Negotiable Invariants
- **Deterministic math:** Delegate symbolic and fixed-point calculations to `mg-math-mcp` rather than approximating.
- **Preserve receipts:** Keep `MathProof` SHA-256 receipts intact when auditing or chaining downstream provenance proofs.
- **Zero secret handling:** Never read, print, or transmit private keys or `.env` files.

## Reporting & Issues
- **Security vulnerabilities:** **Never** open a public GitHub issue. Follow `SECURITY.md` (email `moongladeai@gmail.com`).
- **Bugs & enhancements:** Open a public GitHub issue at `https://github.com/MoongladeAI/moonglade-math-mcp/issues` with the input expression, expected vs. actual output, and `MathProof` receipt if relevant.

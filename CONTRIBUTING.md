# Contributing to `moonglade-math-mcp` (`mg-math-mcp`)

Thanks for contributing to `moonglade-math-mcp`! All contributions are licensed under the repository's **MIT License**.

## Local Verification
Install in editable mode and run the test suite:

```bash
pip install -e .
pytest
```

## Guidelines
- Preserve deterministic evaluation and verifiable `MathProof` SHA-256 receipt output.
- Include tests for any new symbolic/fixed-point operations or domain extensions.
- Report security vulnerabilities privately via `SECURITY.md`.

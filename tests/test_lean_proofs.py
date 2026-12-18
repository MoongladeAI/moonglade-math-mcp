from types import SimpleNamespace
from unittest.mock import patch

from mcp_math_engine.modules.lean_proofs import (
    check_lexical_guards,
    verify_lean_proof,
)


def test_lean_graceful_absence():
    with patch("mcp_math_engine.modules.lean_proofs.detect_lean_binary", return_value=None):
        res = verify_lean_proof("theorem t : 1 + 1 = 2 := rfl")
    assert res["available"] is False
    assert res["verified"] is False
    assert "proof_sha256" in res


def test_lean_lexical_guards():
    code = "#eval 1 + 1\ntheorem t : True := trivial"
    violations = check_lexical_guards(code)
    assert any("#eval" in v for v in violations)

    with patch("mcp_math_engine.modules.lean_proofs.detect_lean_binary", return_value="lean"):
        res = verify_lean_proof(code)
    assert res["available"] is True
    assert res["verified"] is False
    assert res["violations"]


def test_lean_sorry_rejected():
    with (
        patch("mcp_math_engine.modules.lean_proofs.detect_lean_binary", return_value="lean"),
        patch(
            "mcp_math_engine.modules.lean_proofs.subprocess.run",
            return_value=SimpleNamespace(returncode=0, stdout="", stderr="warning: declaration uses 'sorry'"),
        ),
        patch("mcp_math_engine.modules.lean_proofs.get_lean_version", return_value="Lean (version 4.12.0)"),
    ):
        res = verify_lean_proof("theorem t : 1 + 1 = 2 := by sorry")
    assert res["verified"] is False
    assert res["sorry_free"] is False


def test_lean_verified_success():
    with (
        patch("mcp_math_engine.modules.lean_proofs.detect_lean_binary", return_value="lean"),
        patch(
            "mcp_math_engine.modules.lean_proofs.subprocess.run",
            return_value=SimpleNamespace(returncode=0, stdout="", stderr=""),
        ),
        patch("mcp_math_engine.modules.lean_proofs.get_lean_version", return_value="Lean (version 4.12.0)"),
    ):
        res = verify_lean_proof("theorem t : 1 + 1 = 2 := rfl")
    assert res["available"] is True
    assert res["verified"] is True
    assert res["sorry_free"] is True
    assert res["lean_version"] == "Lean (version 4.12.0)"
    assert len(res["proof_sha256"]) == 64

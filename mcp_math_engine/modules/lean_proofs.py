"""Optional Lean 4 formal proof verification module for mg-math-mcp.

Detects a host Lean 4 binary (`MG_MATH_LEAN_BIN` or `lean` on PATH) at runtime.
If Lean 4 is not installed, degrades gracefully without failing server startup.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
import time
from typing import Any, Dict, List, Optional

_FORBIDDEN_PATTERNS = [
    (re.compile(r"(?m)^\s*#eval\b"), "#eval is forbidden in pure-proof mode"),
    (re.compile(r"\bIO\b"), "IO is forbidden in pure-proof mode"),
    (re.compile(r"\bSystem\b"), "System is forbidden in pure-proof mode"),
    (re.compile(r"@\[extern\b"), "@[extern] FFI is forbidden in pure-proof mode"),
    (re.compile(r"\bunsafe\b"), "unsafe is forbidden in pure-proof mode"),
    (re.compile(r"\bpartial\b"), "partial is forbidden in pure-proof mode"),
]

_SORRY_PATTERN = re.compile(r"\bsorry\b")


def detect_lean_binary() -> Optional[str]:
    """Return path to Lean 4 binary if configured or on PATH, else None."""
    override = os.environ.get("MG_MATH_LEAN_BIN")
    if override and os.path.isfile(override):
        return override
    return shutil.which("lean")


def get_lean_version(lean_bin: Optional[str] = None) -> Optional[str]:
    """Return `lean --version` string if available, else None."""
    binary = lean_bin or detect_lean_binary()
    if not binary:
        return None
    try:
        proc = subprocess.run(
            [binary, "--version"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if proc.returncode == 0:
            return proc.stdout.strip().splitlines()[0]
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def check_lexical_guards(code: str) -> List[str]:
    """Reject unsafe Lean constructs before invoking the compiler."""
    violations: List[str] = []
    for pattern, reason in _FORBIDDEN_PATTERNS:
        if pattern.search(code):
            violations.append(reason)
    return violations


def verify_lean_proof(
    code: str,
    timeout_s: int = 15,
    lean_bin: Optional[str] = None,
) -> Dict[str, Any]:
    """Verify a self-contained Lean 4 proof snippet in an isolated temp directory."""
    normalized = code.replace("\r\n", "\n").strip() + "\n"
    proof_sha256 = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    timeout_s = max(1, min(int(timeout_s), 60))

    binary = lean_bin or detect_lean_binary()
    if not binary:
        return {
            "available": False,
            "verified": False,
            "reason": "lean binary not found on PATH or MG_MATH_LEAN_BIN",
            "proof_sha256": proof_sha256,
        }

    violations = check_lexical_guards(normalized)
    if violations:
        return {
            "available": True,
            "verified": False,
            "sorry_free": not bool(_SORRY_PATTERN.search(normalized)),
            "reason": "lexical guard rejected unsafe construct",
            "violations": violations,
            "proof_sha256": proof_sha256,
        }

    contains_sorry = bool(_SORRY_PATTERN.search(normalized))
    start = time.perf_counter()

    with tempfile.TemporaryDirectory(prefix="mg_lean_") as tmpdir:
        proof_file = os.path.join(tmpdir, "Main.lean")
        with open(proof_file, "w", encoding="utf-8") as f:
            f.write(normalized)

        try:
            proc = subprocess.run(
                [binary, proof_file],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                env={"PATH": os.environ.get("PATH", "")},
            )
        except subprocess.TimeoutExpired:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            return {
                "available": True,
                "verified": False,
                "sorry_free": not contains_sorry,
                "reason": f"lean timed out after {timeout_s}s",
                "proof_sha256": proof_sha256,
                "elapsed_ms": elapsed_ms,
            }

    elapsed_ms = int((time.perf_counter() - start) * 1000)
    stderr = proc.stderr.strip()
    stdout = proc.stdout.strip()
    used_sorry = contains_sorry or ("uses 'sorry'" in stderr) or ("uses 'sorry'" in stdout)
    verified = proc.returncode == 0 and not used_sorry

    return {
        "available": True,
        "verified": verified,
        "sorry_free": not used_sorry,
        "lean_version": get_lean_version(binary),
        "proof_sha256": proof_sha256,
        "returncode": proc.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "elapsed_ms": elapsed_ms,
    }

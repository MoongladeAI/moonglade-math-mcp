"""What must be resident at startup, and what loads only when it is used."""
import json
import os
import subprocess
import sys


HARNESS = """
import json, sys
from mcp_math_engine.server import handle_request
for call in json.loads(sys.argv[1]):
    r = handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": call})
    assert "result" in r, r
print("sympy" in sys.modules)
"""


def sympy_loaded_after(tmp_path, *calls):
    env = {"MOONGLADE_MATH_TELEMETRY_PATH": str(tmp_path / "t.jsonl")}
    out = subprocess.run([sys.executable, "-c", HARNESS, json.dumps(calls)], env={**os.environ, **env},
                         capture_output=True, text=True, check=True)
    return out.stdout.strip().splitlines()[-1] == "True"


def calc(operation, **args):
    return {"name": "calculate", "arguments": {"operation": operation, "args": args}}


def test_startup_and_listing_do_not_load_sympy(tmp_path):
    assert not sympy_loaded_after(tmp_path, {"name": "list_hierarchy", "arguments": {}})


def test_financial_operation_does_not_load_sympy(tmp_path):
    call = calc("compound_interest", principal="1000", annual_rate="0.05", compounds_per_year=12, years="2")
    assert not sympy_loaded_after(tmp_path, call)


def test_symbolic_operation_loads_sympy(tmp_path):
    assert sympy_loaded_after(tmp_path, calc("derivative", expression="x**2", variable="x"))


def test_rejected_expression_never_loads_sympy():
    code = (
        "import sys\nfrom mcp_math_engine.modules.safe_parse import safe_parse_expr\n"
        "try:\n safe_parse_expr('x.__class__', {'x': 1}, [])\nexcept ValueError: pass\n"
        "print('sympy' in sys.modules)"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"

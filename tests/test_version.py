"""The version a client sees must be the version that was released."""
import re
from pathlib import Path

from mcp_math_engine.server import handle_request


def test_server_reports_the_package_version():
    pyproject = (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    expected = re.search(r'^version = "([^"]+)"', pyproject, re.M).group(1)
    resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert resp["result"]["serverInfo"]["version"] == expected

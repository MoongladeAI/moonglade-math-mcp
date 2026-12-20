from mcp_math_engine.server import handle_request


def test_tools_list_declares_all_four_hints():
    resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    tools = {t["name"]: t for t in resp["result"]["tools"]}
    assert "calculate" in tools
    assert "list_hierarchy" in tools
    for name, tool in tools.items():
        ann = tool.get("annotations", {})
        for hint in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
            assert hint in ann and isinstance(ann[hint], bool), f"{name} missing boolean {hint}"


def test_calculate_tool_call():
    resp = handle_request({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "calculate",
            "arguments": {"operation": "arithmetic", "args": {"expression": "2 + 3"}},
        },
    })
    assert "result" in resp


def test_list_hierarchy_tool_call():
    resp = handle_request({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "list_hierarchy", "arguments": {}},
    })
    assert "result" in resp

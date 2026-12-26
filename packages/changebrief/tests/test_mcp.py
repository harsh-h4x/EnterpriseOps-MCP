"""A real MCP SDK stdio client starts the installed server."""
import asyncio
import json
import os
import sys

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def test_real_mcp_stdio():
    async def run():
        env = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "LANG", "LC_ALL", "PYTHONPATH")}
        params = StdioServerParameters(command=sys.executable, args=["-m", "changebrief.server"], env=env)
        with anyio.fail_after(15):
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = (await session.list_tools()).tools
                    assert {tool.name for tool in tools} == {"assess_change", "change_request_schema"}
                    assert all(t.annotations.readOnlyHint for t in tools)
                    schema = await session.call_tool("change_request_schema", {})
                    assert not schema.isError
                    raw = '{"schema_version":"1.0","change_id":"DEMO-STDIO"}'
                    result = await session.call_tool("assess_change", {"request_json": raw})
                    assert not result.isError
                    assert result.structuredContent["status"] == "documentation_gaps"
                    assert result.structuredContent["approval_granted"] is False
                    assert result.structuredContent["change_id"] == "DEMO-STDIO"
                    invalid = await session.call_tool("assess_change", {"request_json": "non-json"})
                    assert invalid.isError
                    unknown = await session.call_tool("assess_change", {"request_json": json.dumps({"path": "/tmp/no"})})
                    assert unknown.isError
    asyncio.run(run())

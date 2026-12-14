"""MCP client: starts the server, discovers its tools and calls them. The agent has no other way to reach a tool."""
import json
import os
import sys
from pathlib import Path

from mcp import Client, MCPError, StdioServerParameters

SERVER = Path(__file__).resolve().parent.parent / "server" / "study_server.py"


class StudyMCPClient:
    def __init__(self, env: dict | None = None):
        params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env={**os.environ, **(env or {})})
        self._client = Client(params, read_timeout_seconds=20)
        self.tools: list[dict] = []

    async def __aenter__(self):
        await self._client.__aenter__()
        # Tool discovery: names, descriptions and JSON Schemas come from the server.
        listed = await self._client.list_tools()
        self.tools = [{"name": t.name, "description": t.description, "parameters": t.input_schema}
                      for t in listed.tools]
        return self

    async def __aexit__(self, *exc):
        return await self._client.__aexit__(*exc)

    async def call(self, name: str, arguments: dict) -> dict:
        """Call a tool through MCP. Every failure is returned as a normal result so that the agent can react."""
        try:
            result = await self._client.call_tool(name, arguments)
        except (MCPError, TimeoutError, OSError) as error:
            return {"status": "error", "error": str(error) or type(error).__name__}
        text = "\n".join(c.text for c in result.content if c.type == "text")
        if result.is_error:
            return {"status": "error", "error": text}
        return json.loads(text)

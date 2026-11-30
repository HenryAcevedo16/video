"""Exercise discovery and UTF-8 round trips over MCP stdio without an IDE."""

import argparse
import asyncio
from importlib.metadata import version
import json
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations


def serve(actor):
    server = FastMCP("phase0")

    @server.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
    def phase0_echo(text: str) -> dict[str, str]:
        """Return supplied text and the configured identity."""
        return {"actor": actor, "text": text}

    server.run(transport="stdio")


async def probe(actor):
    text = "áñ€🎬"
    params = StdioServerParameters(
        command=sys.executable, args=["-B", str(Path(__file__).resolve()), "--actor", actor],
        encoding="utf-8", encoding_error_handler="strict",
    )
    async with stdio_client(params) as (receive, send):
        async with ClientSession(receive, send) as client:
            initialization = await client.initialize()
            tools = await client.list_tools()
            tool = next(tool for tool in tools.tools if tool.name == "phase0_echo")
            if set(tool.inputSchema["properties"]) != {"text"}:
                raise RuntimeError("Unexpected client-visible tool inputs")
            result = await client.call_tool("phase0_echo", {"text": text})
            if result.isError or result.structuredContent != {"actor": actor, "text": text}:
                raise RuntimeError("MCP actor or UTF-8 round trip failed")
            return {"protocol": initialization.protocolVersion, "echo": result.structuredContent}


async def self_test():
    results = {}
    for actor in ("codex", "gemini"):
        results[actor] = await asyncio.wait_for(probe(actor), timeout=15)
    print(json.dumps({"sdk": version("mcp"), "results": results}))


if __name__ == "__main__":
    arguments = argparse.ArgumentParser()
    mode = arguments.add_mutually_exclusive_group(required=True)
    mode.add_argument("--actor", choices=("codex", "gemini"))
    mode.add_argument("--self-test", action="store_true")
    args = arguments.parse_args()
    if args.self_test:
        asyncio.run(self_test())
    else:
        serve(args.actor)

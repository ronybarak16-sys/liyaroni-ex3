"""Smoke test client for the gmail-calendar stdio MCP server."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    """Start the gmail-calendar server, list tools, and call list_events."""
    env = os.environ.copy()
    env["GOOGLE_PRIVATE_DIR"] = r"C:\my-private"

    server_params = StdioServerParameters(
        command="uv",
        args=[
            "--directory",
            str(Path(__file__).resolve().parent),
            "run",
            "gmail-calendar",
        ],
        env=env,
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            print("Tools:")
            for tool in tools_result.tools:
                print(f" - {tool.name}: {tool.description}")

            events_result = await session.call_tool(
                "list_events", arguments={"days_ahead": 1}
            )
            print("\nlist_events(days_ahead=1):")
            for block in events_result.content:
                print(getattr(block, "text", block))


if __name__ == "__main__":
    asyncio.run(main())

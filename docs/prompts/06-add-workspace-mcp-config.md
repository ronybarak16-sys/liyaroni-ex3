# Prompt 06: Add Antigravity Workspace MCP Config

**Timestamp:** `2026-11-25T15:42:51+02:00`

## Prompt

> Add this MCP server to Antigravity's workspace MCP config file .agents/mcp_config.json (create it if missing): name "gmail-calendar", command "uv", args ["run", "--directory", "<this folder>", "server.py"], env GOOGLE_PRIVATE_DIR = C:\my-private. Keep valid JSON and show me the final file.

## Outcome

- Created `.agents/mcp_config.json` and root entrypoint `server.py`.
- Validated JSON with `python -m json.tool` and re-ran unit tests (3/3 passed).

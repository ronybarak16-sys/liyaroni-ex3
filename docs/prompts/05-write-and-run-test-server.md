# Prompt 05: Write and Run `test_server.py`

**Timestamp:** `2026-11-25T15:41:07+02:00`

## Prompt

> Write and run a small test script, test_server.py, that starts the server, asks it for its list of tools, and calls list_events with days_ahead=1. Set GOOGLE_PRIVATE_DIR=C:\my-private for the test. Show me the output.

## Outcome

- Created `test_server.py` (46 lines) using `mcp.client.stdio` and `ClientSession` with `GOOGLE_PRIVATE_DIR=C:\my-private`.
- Ran `python test_server.py` and reported `ModuleNotFoundError: No module named 'mcp'` because `uv` was not installed on `PATH` and `C:\my-private` was absent in that environment.

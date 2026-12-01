# Prompt 03: Build `gmail-calendar` MCP Server

**Timestamp:** `2026-11-25T15:35:24+02:00`

## Prompt

> Build an MCP server in Python in the current folder, named "gmail-calendar". Use the official MCP Python SDK (FastMCP), run it with uv, and use the stdio transport. It must reuse the Google client and token.json from last week. They are in the private folder C:\my-private; read that path from the environment variable GOOGLE_PRIVATE_DIR. Never copy these files into this project, never print secrets, and never open a browser from the server. Expose exactly these tools, each with a short, clear English description: 1. search_emails(query, max_results) 2. read_email(message_id) 3. create_draft(to, subject, body) - a DRAFT only 4. list_events(days_ahead) 5. find_free_slots(date, duration_minutes) 6. create_event(title, start, end, description) There must be NO tool that sends or deletes anything. Time zone: Asia/Jerusalem. Keep each Python file under 150 lines. Add a .gitignore for token.json, client_secret*.json, credentials.json and .env. Write a README.md that explains how to run it.

## Outcome

- Created `pyproject.toml`, `.gitignore`, `README.md`, `src/gmail_calendar/__init__.py`, `src/gmail_calendar/auth.py`, `src/gmail_calendar/gmail_tools.py`, `src/gmail_calendar/calendar_tools.py`, `src/gmail_calendar/server.py`, and `tests/test_gmail_calendar.py`.
- Verified all Python files are under 150 lines, syntax checks pass, and 3/3 mocked unit tests pass.

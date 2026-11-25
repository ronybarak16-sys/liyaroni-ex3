# gmail-calendar

A Python MCP server built with the official MCP Python SDK (`FastMCP`) using the `stdio` transport. It provides safe Gmail (read and draft-only) and Google Calendar tools configured for the `Asia/Jerusalem` time zone.

## Exposed Tools

1. `search_emails(query, max_results)` — Search Gmail messages matching a query string.
2. `read_email(message_id)` — Read the full content and headers of a Gmail message by ID.
3. `create_draft(to, subject, body)` — Create a Gmail draft without sending it.
4. `list_events(days_ahead)` — List upcoming Google Calendar events in `Asia/Jerusalem`.
5. `find_free_slots(date, duration_minutes)` — Find free time slots of at least `duration_minutes` on a `YYYY-MM-DD` date in `Asia/Jerusalem`.
6. `create_event(title, start, end, description)` — Create a Google Calendar event in `Asia/Jerusalem`.

No tool sends emails or deletes emails, drafts, or calendar events.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) and Python 3.11+
- Environment variable `GOOGLE_PRIVATE_DIR` pointing to your private credentials directory (for example `C:\my-private`) containing:
  - `token.json` (pre-authorized OAuth token with refresh token)
  - Your Google OAuth client file (`client_secret*.json` or `credentials.json`)

The server never copies these files into this project, never prints secrets, and never opens a browser.

## Setup & Run

Install dependencies with `uv`:

```powershell
uv sync
```

Set `GOOGLE_PRIVATE_DIR` and run the server over `stdio`:

```powershell
$env:GOOGLE_PRIVATE_DIR = "C:\my-private"
uv run gmail-calendar
```

## MCP Client Configuration Example

```json
{
  "mcpServers": {
    "gmail-calendar": {
      "command": "uv",
      "args": ["--directory", "C:\\VibeCoding\\L07", "run", "gmail-calendar"],
      "env": {
        "GOOGLE_PRIVATE_DIR": "C:\\my-private"
      }
    }
  }
}
```

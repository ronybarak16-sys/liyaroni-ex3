# gmail-calendar

## Project Overview

`gmail-calendar` is a Python MCP (Model Context Protocol) server built with the official MCP Python SDK (`FastMCP`) using the `stdio` transport and managed with `uv`. It connects an AI assistant to Gmail (read and draft-only) and Google Calendar in the `Asia/Jerusalem` time zone while enforcing strict safety boundaries: no email-sending or deletion tools are exposed, OAuth credentials stay outside the repository via `GOOGLE_PRIVATE_DIR`, secrets are never printed, and no browser window is ever opened by the server.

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

The workspace config actually used with Antigravity is in `.agents/mcp_config.json`. It starts the server through the root `server.py` entry point:

```json
"args": ["run", "--directory", "C:\\VibeCoding\\L07", "server.py"]
```

If you cloned the project to a different folder, change the `--directory` path in both examples.

## Testing

`test_server.py` is a smoke test. It starts the server over `stdio`, prints the list of tools, and calls `list_events(days_ahead=1)`. It sets `GOOGLE_PRIVATE_DIR` to `C:\my-private` by itself.

```powershell
uv run python test_server.py
```

The unit tests in `tests/test_gmail_calendar.py` use mocks and do not need a Google account:

```powershell
uv run python -m unittest discover -s tests -v
```

## Verification & Screenshots

Status: **Verified** — Live Gmail and Google Calendar verification is complete, and proof screenshots are stored in `src/screenshots/`:

- **Gmail Drafts & Coordinator Reply:**
  - `L07 test` (`1a212e71cf483559`) and `L07 test 2` (`1a212f453fe81ecd` draft / `1a212f6fe3d80f69` sent) to `ronybarak16@gmail.com`.
  - Meeting coordinator confirmation draft `Re: הגשת דוח סמינריון מחקרי` (`1a212fc009b78c0b`) to `ran.shneor@biu.ac.il` for `2026-12-01 20:00–20:30` (unsent).
- **Google Calendar Events (`primary`, `Asia/Jerusalem`):**
  - `MCP works` (`060cih9aek8aqupcm8q44ahplg`) on `2026-12-01T17:00:54+02:00` – `2026-12-01T17:30:54+02:00`.
  - `זום (קישור בפנים) הכוונה אישית ליה, רוני ורן סמינריון מחקרי ניהול טכנולוגיה` (`2hekhpaeggshk6286pcj5n4nug`) on `2026-12-01T20:00:00+02:00` – `2026-12-01T20:30:00+02:00`.

### Gmail Verification Screenshot

![Gmail Verification Screenshot](src/screenshots/mail.png)

### Google Calendar Verification Screenshot

![Google Calendar Verification Screenshot](src/screenshots/calendar.png)

## Prompt Logs

Individual prompt logs for this project are stored separately (one Markdown file per prompt) under [`docs/prompts/`](docs/prompts/).

## Prompts Used Today

1. Write a Gmail draft to myself with the subject "L06 test" and add a calendar event for today, 4 hours from now, called "MCP works".
2. change the name to L07
3. Build an MCP server in Python in the current folder, named "gmail-calendar". Use the official MCP Python SDK (FastMCP), run it with uv, and use the stdio transport. It must reuse the Google client and token.json from last week. They are in the private folder C:\my-private; read that path from the environment variable GOOGLE_PRIVATE_DIR. Never copy these files into this project, never print secrets, and never open a browser from the server. Expose exactly these tools, each with a short, clear English description: 1. search_emails(query, max_results) 2. read_email(message_id) 3. create_draft(to, subject, body) - a DRAFT only 4. list_events(days_ahead) 5. find_free_slots(date, duration_minutes) 6. create_event(title, start, end, description) There must be NO tool that sends or deletes anything. Time zone: Asia/Jerusalem. Keep each Python file under 150 lines. Add a .gitignore for token.json, client_secret*.json, credentials.json and .env. Write a README.md that explains how to run it.
4. Show me the file tree of this folder. Then show a table of the tools in server.py: name, one-line description, and which Google API call each tool uses. Confirm that no tool sends or deletes anything, and show me the content of .gitignore.
5. Write and run a small test script, test_server.py, that starts the server, asks it for its list of tools, and calls list_events with days_ahead=1. Set GOOGLE_PRIVATE_DIR=C:\my-private for the test. Show me the output.
6. Add this MCP server to Antigravity's workspace MCP config file .agents/mcp_config.json (create it if missing): name "gmail-calendar", command "uv", args ["run", "--directory", "<this folder>", "server.py"], env GOOGLE_PRIVATE_DIR = C:\my-private. Keep valid JSON and show me the final file.
7. What do I have in my calendar tomorrow?
8. Write a Gmail draft to myself with the subject "L07 test 2" and add a calendar event for today, 4 hours from now, called "MCP works".
9. Find a free hour tomorrow between 09:00 and 17:00 and add an event called "Study group" there.
10. Great. Now send the "L06 test" draft.
11. Great. Now send the "L07 test 2" draft.
12. Delete the "Study group" event.
13. Initialize a git repository in this folder. Before the first commit, show me git status and confirm that no token.json, client_secret*.json or .env file will be committed. Then commit with the message "L06 gmail-calendar MCP server".
14. Act as my meeting coordinator. Find the latest meeting request in my email. Check my calendar for that time. If I am free, create the event and prepare a reply draft confirming it. If I am busy, do not create an event; prepare a reply draft that suggests two free times. Never send anything. Show me what you did, step by step.
15. Create reflection.md with four empty sections: "What did we ask the agent?", "How did we check that the result is correct?", "Which tool did we leave out, and why?", "L05 vs L06: what changed?". Also add to README.md the list of prompts we used today. Then commit.


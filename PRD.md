# Product Requirements Document (PRD): `gmail-calendar` MCP Server

## 1. Project Objective

Build a lightweight, safety-constrained Python Model Context Protocol (MCP) server named `gmail-calendar` using the official MCP Python SDK (`FastMCP`) and `uv` over the `stdio` transport. The server enables an AI assistant to search/read Gmail messages, draft replies, inspect Google Calendar availability in `Asia/Jerusalem`, and schedule events while strictly prohibiting sending emails or deleting emails, drafts, or calendar events.

---

## 2. Scope & Non-Functional Constraints

- **Runtime & Packaging:** Python 3.11+, managed with `uv` (`pyproject.toml` + `gmail-calendar` script entry point and root `server.py` entry point).
- **Transport:** `stdio` (`mcp.run(transport="stdio")`).
- **Authentication & Secrets Hygiene:**
  - Read credentials path from the `GOOGLE_PRIVATE_DIR` environment variable (e.g., `C:\my-private`).
  - Reuse existing `token.json` and Google OAuth client config (`credentials.json` or `client_secret*.json`).
  - Never copy credentials into the project, never log or print secrets, and never launch a browser (`InstalledAppFlow` is prohibited; expired tokens refresh silently via `refresh_token` or raise an explicit error).
  - `.gitignore` must exclude `token.json`, `client_secret*.json`, `credentials.json`, and `.env`.
- **Time Zone:** All date/time parsing, availability checks, and event creation use `Asia/Jerusalem`.
- **Code Maintainability:** Every Python file in the project must remain under 150 lines.
- **Safety Guardrail:** Expose **no** tool capable of sending emails or deleting emails, drafts, or calendar events.

---

## 3. Functional Requirements

The server (`src/gmail_calendar/server.py`) must expose **exactly** the following six tools, each with a concise English description:

| ID | Tool Signature | Responsibility | Underlying Google API |
| --- | --- | --- | --- |
| FR-1 | `search_emails(query, max_results=10)` | Search Gmail messages using Gmail query syntax and return summary metadata (`id`, `thread_id`, `subject`, `from`, `date`, `snippet`). | `gmail.v1`: `users().messages().list` + `get(format="metadata")` |
| FR-2 | `read_email(message_id)` | Retrieve full headers and decoded body (`text/plain` preferred, `text/html` fallback) for a Gmail message ID. | `gmail.v1`: `users().messages().get(format="full")` |
| FR-3 | `create_draft(to, subject, body)` | Create a Gmail draft message without sending it. | `gmail.v1`: `users().drafts().create` |
| FR-4 | `list_events(days_ahead=7)` | List upcoming events on the `primary` calendar over the next `days_ahead` days in `Asia/Jerusalem`. | `calendar.v3`: `events().list` |
| FR-5 | `find_free_slots(date, duration_minutes=30)` | Query busy intervals on `primary` for a `YYYY-MM-DD` date and return free slots of at least `duration_minutes`. | `calendar.v3`: `freebusy().query` |
| FR-6 | `create_event(title, start, end, description="")` | Create a calendar event on `primary` in `Asia/Jerusalem`. | `calendar.v3`: `events().insert` |

### Integration Requirements
- **FR-7 (Workspace MCP Config):** Register the server in `.agents/mcp_config.json` under `mcpServers["gmail-calendar"]` invoking `uv run --directory C:\VibeCoding\L07 server.py` with `GOOGLE_PRIVATE_DIR` set.
- **FR-8 (Documentation & Evidence):** Provide `README.md` (overview, setup, `uv` execution, MCP config, testing, and embedded proof screenshots at `src/screenshots/mail.png` and `src/screenshots/calendar.png`), `PRD.md`, `reflection.md`, and individual per-prompt Markdown logs in `docs/prompts/`.

---

## 4. Gmail & Google Calendar Workflow

A primary end-to-end workflow supported by these tools is automated **Meeting Coordination**:

1. **Discover Request (`search_emails`):** Query recent inbox messages for meeting requests or calendar invites.
2. **Extract Details (`read_email`):** Read the full message to identify organizer, co-attendees, topic, proposed date/time, and meeting link.
3. **Check Availability (`list_events` / `find_free_slots`):** Inspect the user's `primary` calendar in `Asia/Jerusalem` for conflicts during the requested interval.
4. **Act Safely Based on Availability:**
   - **If free:** Call `create_event` to add the meeting to the user's calendar, then call `create_draft` to prepare a confirmation reply draft in Gmail.
   - **If busy:** Do **not** create a calendar event; use `find_free_slots` to identify two open intervals and call `create_draft` to prepare a polite reply suggesting those alternatives.
5. **Human-in-the-Loop Guarantee:** Because no send tool exists, the user always reviews and manually sends any prepared draft.

*(Verified live end-to-end: Gmail drafts `L07 test`, `L07 test 2`, and `Re: הגשת דוח סמינריון מחקרי` (`1a212fc009b78c0b`) along with Google Calendar events `MCP works` (`060cih9aek8aqupcm8q44ahplg`) and the `2026-12-01 20:00–20:30` Zoom meeting (`2hekhpaeggshk6286pcj5n4nug`) are confirmed present, with screenshot proof stored in `src/screenshots/mail.png` and `src/screenshots/calendar.png`.)*

---

## 5. Success Criteria

- **Tool Surface:** `server.py` registers only the 6 approved tools; static inspection and tests confirm zero send or delete API calls.
- **Code & Config Quality:**
  - All `.py` files pass syntax checks and stay under 150 lines (`tests/test_gmail_calendar.py` enforces this automatically).
  - Unit tests (`tests/test_gmail_calendar.py`) pass for Gmail, Calendar, and line-count constraints.
  - `.agents/mcp_config.json` validates as JSON and points to `server.py` with `GOOGLE_PRIVATE_DIR`.
- **Live Verification & Evidence (Completed):**
  - Gmail and Google Calendar contain the verified drafts and scheduled events (`L07 test`, `L07 test 2`, `Re: הגשת דוח סמינריון מחקרי`, `MCP works`, and the `2026-12-01 20:00–20:30` Zoom meeting) without any unauthorized sends or deletions.
  - Screenshot proof files (`src/screenshots/mail.png` and `src/screenshots/calendar.png`) are committed in the repository and embedded in `README.md`.
  - `test_server.py` connects over `stdio`, enumerates all 6 tools, and invokes `list_events(days_ahead=1)` when `uv` and `GOOGLE_PRIVATE_DIR` are present.
- **Repository Hygiene:** `.gitignore` blocks all secret files, `docs/prompts/` stores individual prompt logs, and `git status` confirms no credentials are tracked or committed.

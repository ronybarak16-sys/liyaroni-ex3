"""FastMCP stdio server exposing read/draft Gmail and Calendar tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from gmail_calendar.auth import build_calendar_service, build_gmail_service
from gmail_calendar.calendar_tools import (
    create_event_impl,
    find_free_slots_impl,
    list_events_impl,
)
from gmail_calendar.gmail_tools import (
    create_draft_impl,
    read_email_impl,
    search_emails_impl,
)

mcp = FastMCP("gmail-calendar")


@mcp.tool(description="Search Gmail messages matching a query string.")
def search_emails(query: str, max_results: int = 10) -> list[dict[str, str]]:
    """Search Gmail messages matching query."""
    return search_emails_impl(build_gmail_service(), query, max_results)


@mcp.tool(description="Read the full content and headers of a Gmail message by ID.")
def read_email(message_id: str) -> dict[str, Any]:
    """Read a Gmail message by ID."""
    return read_email_impl(build_gmail_service(), message_id)


@mcp.tool(description="Create a Gmail draft without sending it.")
def create_draft(to: str, subject: str, body: str) -> dict[str, str]:
    """Create a Gmail draft only."""
    return create_draft_impl(build_gmail_service(), to, subject, body)


@mcp.tool(description="List upcoming Google Calendar events in Asia/Jerusalem.")
def list_events(days_ahead: int = 7) -> list[dict[str, str]]:
    """List upcoming events for the next days_ahead days."""
    return list_events_impl(build_calendar_service(), days_ahead)


@mcp.tool(
    description=(
        "Find free time slots of at least duration_minutes on a YYYY-MM-DD date "
        "in Asia/Jerusalem."
    )
)
def find_free_slots(date: str, duration_minutes: int = 30) -> list[dict[str, Any]]:
    """Find available time intervals on the specified date."""
    return find_free_slots_impl(build_calendar_service(), date, duration_minutes)


@mcp.tool(description="Create a Google Calendar event in Asia/Jerusalem.")
def create_event(
    title: str, start: str, end: str, description: str = ""
) -> dict[str, str]:
    """Create a calendar event in Asia/Jerusalem."""
    return create_event_impl(
        build_calendar_service(), title, start, end, description
    )


def main() -> None:
    """Run the gmail-calendar MCP server over stdio."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

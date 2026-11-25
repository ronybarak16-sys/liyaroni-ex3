"""Unit tests for gmail-calendar MCP server helpers and constraints."""

from __future__ import annotations

import base64
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gmail_calendar.calendar_tools import (  # noqa: E402
    create_event_impl,
    find_free_slots_impl,
    list_events_impl,
)
from gmail_calendar.gmail_tools import (  # noqa: E402
    create_draft_impl,
    read_email_impl,
    search_emails_impl,
)


class ProjectConstraintTests(unittest.TestCase):
    def test_python_files_under_150_lines(self) -> None:
        root = Path(__file__).resolve().parents[1]
        for py_file in root.rglob("*.py"):
            if ".venv" in py_file.parts:
                continue
            lines = py_file.read_text(encoding="utf-8").splitlines()
            self.assertLess(
                len(lines), 150, f"{py_file} has {len(lines)} lines (>= 150)"
            )


class GmailToolsTests(unittest.TestCase):
    def test_search_and_read_and_draft(self) -> None:
        service = MagicMock()
        service.users().messages().list().execute.return_value = {
            "messages": [{"id": "m1"}]
        }
        encoded = base64.urlsafe_b64encode(b"Hello body").decode("ascii")
        service.users().messages().get().execute.return_value = {
            "id": "m1",
            "threadId": "t1",
            "snippet": "Hello",
            "payload": {
                "mimeType": "multipart/alternative",
                "headers": [
                    {"name": "Subject", "value": "Test"},
                    {"name": "From", "value": "a@example.com"},
                    {"name": "To", "value": "b@example.com"},
                    {"name": "Date", "value": "Wed, 25 Nov 2026 15:00:00 +0200"},
                ],
                "parts": [
                    {"mimeType": "text/plain", "body": {"data": encoded}},
                ],
            },
        }
        service.users().drafts().create().execute.return_value = {
            "id": "d1",
            "message": {"id": "m2"},
        }

        found = search_emails_impl(service, "Test", 5)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["subject"], "Test")

        msg = read_email_impl(service, "m1")
        self.assertEqual(msg["body"], "Hello body")

        draft = create_draft_impl(service, "b@example.com", "Sub", "Body")
        self.assertEqual(draft["draft_id"], "d1")
        service.users().messages().send.assert_not_called()


class CalendarToolsTests(unittest.TestCase):
    def test_list_find_free_and_create_event(self) -> None:
        service = MagicMock()
        service.events().list().execute.return_value = {
            "items": [
                {
                    "id": "e1",
                    "summary": "Standup",
                    "start": {"dateTime": "2026-11-25T10:00:00+02:00"},
                    "end": {"dateTime": "2026-11-25T10:30:00+02:00"},
                    "status": "confirmed",
                }
            ]
        }
        events = list_events_impl(service, days_ahead=3)
        self.assertEqual(events[0]["title"], "Standup")

        service.freebusy().query().execute.return_value = {
            "calendars": {
                "primary": {
                    "busy": [
                        {
                            "start": "2026-11-25T09:00:00+02:00",
                            "end": "2026-11-25T12:00:00+02:00",
                        },
                        {
                            "start": "2026-11-25T12:15:00+02:00",
                            "end": "2026-11-25T23:00:00+02:00",
                        },
                    ]
                }
            }
        }
        slots = find_free_slots_impl(service, "2026-11-25", duration_minutes=30)
        self.assertEqual(len(slots), 2)
        self.assertEqual(slots[0]["duration_minutes"], 540)
        self.assertEqual(slots[1]["duration_minutes"], 60)

        service.events().insert().execute.return_value = {
            "id": "e2",
            "summary": "Sync",
            "start": {"dateTime": "2026-11-25T19:00:00+02:00"},
            "end": {"dateTime": "2026-11-25T20:00:00+02:00"},
            "htmlLink": "https://calendar.google.com/event?eid=e2",
        }
        created = create_event_impl(
            service, "Sync", "2026-11-25T19:00:00", "2026-11-25T20:00:00", "Notes"
        )
        self.assertEqual(created["id"], "e2")


if __name__ == "__main__":
    unittest.main()

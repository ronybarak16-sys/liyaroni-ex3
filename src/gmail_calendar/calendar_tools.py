"""Google Calendar helper functions in Asia/Jerusalem (no delete)."""

from __future__ import annotations

from datetime import datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

TIMEZONE_NAME = "Asia/Jerusalem"
TZ = ZoneInfo(TIMEZONE_NAME)


def parse_jerusalem_dt(value: str) -> datetime:
    """Parse an ISO 8601 datetime string into Asia/Jerusalem."""
    dt = datetime.fromisoformat(value.strip())
    if dt.tzinfo is None:
        return dt.replace(tzinfo=TZ)
    return dt.astimezone(TZ)


def list_events_impl(service: Any, days_ahead: int = 7) -> list[dict[str, str]]:
    """List upcoming events from primary calendar over the next days_ahead days."""
    if days_ahead < 1:
        raise ValueError("days_ahead must be at least 1.")
    now = datetime.now(TZ)
    end = now + timedelta(days=days_ahead)
    resp = service.events().list(
        calendarId="primary",
        timeMin=now.isoformat(),
        timeMax=end.isoformat(),
        singleEvents=True,
        orderBy="startTime",
        timeZone=TIMEZONE_NAME,
    ).execute()
    events: list[dict[str, str]] = []
    for item in resp.get("items") or []:
        start_obj, end_obj = item.get("start") or {}, item.get("end") or {}
        events.append({
            "id": str(item.get("id", "")),
            "title": str(item.get("summary", "")),
            "start": str(start_obj.get("dateTime") or start_obj.get("date") or ""),
            "end": str(end_obj.get("dateTime") or end_obj.get("date") or ""),
            "location": str(item.get("location", "")),
            "description": str(item.get("description", "")),
            "status": str(item.get("status", "")),
        })
    return events


def _merge_busy(
    raw_busy: list[dict[str, str]], day_start: datetime, day_end: datetime
) -> list[tuple[datetime, datetime]]:
    """Clamp and merge overlapping busy intervals within [day_start, day_end]."""
    intervals = [
        (max(parse_jerusalem_dt(e["start"]), day_start), min(parse_jerusalem_dt(e["end"]), day_end))
        for e in raw_busy
    ]
    intervals = sorted((s, e) for s, e in intervals if e > s)
    merged: list[tuple[datetime, datetime]] = []
    for start, end in intervals:
        if not merged or start > merged[-1][1]:
            merged.append((start, end))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
    return merged


def _slot_dict(start: datetime, end: datetime) -> dict[str, Any]:
    """Format a free interval dict."""
    return {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "duration_minutes": int((end - start).total_seconds() // 60),
    }


def find_free_slots_impl(
    service: Any, date: str, duration_minutes: int = 30
) -> list[dict[str, Any]]:
    """Find free time intervals of >= duration_minutes on a YYYY-MM-DD date."""
    if duration_minutes < 1:
        raise ValueError("duration_minutes must be at least 1.")
    target_date = datetime.strptime(date.strip(), "%Y-%m-%d").date()
    day_start = datetime.combine(target_date, time.min, tzinfo=TZ)
    day_end = day_start + timedelta(days=1)

    fb = service.freebusy().query(body={
        "timeMin": day_start.isoformat(),
        "timeMax": day_end.isoformat(),
        "timeZone": TIMEZONE_NAME,
        "items": [{"id": "primary"}],
    }).execute()
    raw_busy = ((fb.get("calendars") or {}).get("primary") or {}).get("busy") or []
    merged_busy = _merge_busy(raw_busy, day_start, day_end)

    min_delta = timedelta(minutes=duration_minutes)
    slots: list[dict[str, Any]] = []
    cursor = day_start
    for b_start, b_end in merged_busy:
        if b_start - cursor >= min_delta:
            slots.append(_slot_dict(cursor, b_start))
        cursor = max(cursor, b_end)
    if day_end - cursor >= min_delta:
        slots.append(_slot_dict(cursor, day_end))
    return slots


def create_event_impl(
    service: Any, title: str, start: str, end: str, description: str = ""
) -> dict[str, str]:
    """Create a calendar event on the primary calendar in Asia/Jerusalem."""
    if not title.strip():
        raise ValueError("title must not be empty.")
    start_dt, end_dt = parse_jerusalem_dt(start), parse_jerusalem_dt(end)
    if end_dt <= start_dt:
        raise ValueError("end must be after start.")

    created = service.events().insert(
        calendarId="primary",
        body={
            "summary": title.strip(),
            "description": description,
            "start": {"dateTime": start_dt.isoformat(), "timeZone": TIMEZONE_NAME},
            "end": {"dateTime": end_dt.isoformat(), "timeZone": TIMEZONE_NAME},
        },
    ).execute()
    return {
        "id": str(created.get("id", "")),
        "title": str(created.get("summary", "")),
        "start": str((created.get("start") or {}).get("dateTime", "")),
        "end": str((created.get("end") or {}).get("dateTime", "")),
        "html_link": str(created.get("htmlLink", "")),
    }

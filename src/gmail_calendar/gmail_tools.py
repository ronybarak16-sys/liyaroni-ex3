"""Gmail helper functions (read and draft only; no send or delete)."""

from __future__ import annotations

import base64
from email.message import EmailMessage
from typing import Any


def _header_map(payload: dict[str, Any]) -> dict[str, str]:
    """Convert Gmail payload headers list into a lowercase-key dict."""
    headers = payload.get("headers") or []
    return {
        str(h.get("name", "")).lower(): str(h.get("value", ""))
        for h in headers
        if h.get("name")
    }


def _decode_b64(data: str) -> str:
    """Decode base64url-encoded Gmail message body data."""
    if not data:
        return ""
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded.encode("ascii")).decode(
        "utf-8", errors="replace"
    )


def _extract_body(payload: dict[str, Any]) -> str:
    """Recursively extract text/plain (or fallback text/html) body text."""
    mime_type = str(payload.get("mimeType", "")).lower()
    body_data = (payload.get("body") or {}).get("data", "")
    parts = payload.get("parts") or []

    if not parts:
        return _decode_b64(body_data)

    html_fallback = ""
    for part in parts:
        part_mime = str(part.get("mimeType", "")).lower()
        if part_mime == "text/plain":
            text = _extract_body(part)
            if text:
                return text
        elif part_mime.startswith("multipart/"):
            nested = _extract_body(part)
            if nested:
                return nested
        elif part_mime == "text/html" and not html_fallback:
            html_fallback = _extract_body(part)

    if html_fallback:
        return html_fallback
    if mime_type.startswith("text/") and body_data:
        return _decode_b64(body_data)
    return ""


def search_emails_impl(
    service: Any, query: str, max_results: int = 10
) -> list[dict[str, str]]:
    """Search Gmail messages matching query and return summary metadata."""
    limit = max(1, min(int(max_results), 100))
    resp = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=limit)
        .execute()
    )
    results: list[dict[str, str]] = []
    for item in resp.get("messages") or []:
        msg = (
            service.users()
            .messages()
            .get(
                userId="me",
                id=item["id"],
                format="metadata",
                metadataHeaders=["Subject", "From", "Date"],
            )
            .execute()
        )
        headers = _header_map(msg.get("payload") or {})
        results.append(
            {
                "id": str(msg.get("id", "")),
                "thread_id": str(msg.get("threadId", "")),
                "subject": headers.get("subject", ""),
                "from": headers.get("from", ""),
                "date": headers.get("date", ""),
                "snippet": str(msg.get("snippet", "")),
            }
        )
    return results


def read_email_impl(service: Any, message_id: str) -> dict[str, Any]:
    """Read a full Gmail message by ID."""
    clean_id = message_id.strip()
    if not clean_id:
        raise ValueError("message_id must not be empty.")
    msg = (
        service.users()
        .messages()
        .get(userId="me", id=clean_id, format="full")
        .execute()
    )
    payload = msg.get("payload") or {}
    headers = _header_map(payload)
    return {
        "id": str(msg.get("id", "")),
        "thread_id": str(msg.get("threadId", "")),
        "subject": headers.get("subject", ""),
        "from": headers.get("from", ""),
        "to": headers.get("to", ""),
        "date": headers.get("date", ""),
        "snippet": str(msg.get("snippet", "")),
        "body": _extract_body(payload),
    }


def create_draft_impl(
    service: Any, to: str, subject: str, body: str
) -> dict[str, str]:
    """Create a Gmail draft without sending it."""
    if not to.strip():
        raise ValueError("Recipient 'to' must not be empty.")
    message = EmailMessage()
    message["To"] = to.strip()
    message["Subject"] = subject
    message.set_content(body)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    draft = (
        service.users()
        .drafts()
        .create(userId="me", body={"message": {"raw": raw}})
        .execute()
    )
    draft_msg = draft.get("message") or {}
    return {
        "draft_id": str(draft.get("id", "")),
        "message_id": str(draft_msg.get("id", "")),
        "to": to.strip(),
        "subject": subject,
    }

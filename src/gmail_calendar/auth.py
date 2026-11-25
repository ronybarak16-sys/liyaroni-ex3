"""Google OAuth credential loading and API service builders."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ENV_PRIVATE_DIR = "GOOGLE_PRIVATE_DIR"


def get_private_dir() -> Path:
    """Return the validated directory path from GOOGLE_PRIVATE_DIR."""
    raw_path = os.environ.get(ENV_PRIVATE_DIR, "").strip()
    if not raw_path:
        raise RuntimeError(
            f"Environment variable {ENV_PRIVATE_DIR} is not set."
        )
    private_dir = Path(raw_path).expanduser()
    if not private_dir.is_dir():
        raise RuntimeError(
            f"{ENV_PRIVATE_DIR} directory does not exist: {private_dir}"
        )
    return private_dir


def find_client_file(private_dir: Path) -> Path | None:
    """Locate credentials.json or client_secret*.json in private_dir."""
    creds_file = private_dir / "credentials.json"
    if creds_file.is_file():
        return creds_file
    matches = sorted(private_dir.glob("client_secret*.json"))
    for match in matches:
        if match.is_file():
            return match
    return None


def _read_client_id_secret(client_file: Path) -> tuple[str | None, str | None]:
    """Read client_id and client_secret from a Google OAuth client file."""
    data = json.loads(client_file.read_text(encoding="utf-8"))
    section = data.get("installed") or data.get("web") or {}
    return section.get("client_id"), section.get("client_secret")


def load_credentials() -> Credentials:
    """Load and silently refresh Google OAuth credentials from token.json."""
    private_dir = get_private_dir()
    token_path = private_dir / "token.json"
    if not token_path.is_file():
        raise RuntimeError(f"token.json not found in {private_dir}.")

    token_data = json.loads(token_path.read_text(encoding="utf-8"))
    if not token_data.get("client_id") or not token_data.get("client_secret"):
        client_file = find_client_file(private_dir)
        if client_file is None:
            raise RuntimeError(
                f"No client_secret*.json or credentials.json found in {private_dir}."
            )
        client_id, client_secret = _read_client_id_secret(client_file)
        if client_id and client_secret:
            token_data["client_id"] = client_id
            token_data["client_secret"] = client_secret

    creds = Credentials.from_authorized_user_info(token_data)
    if not creds.valid:
        if not creds.refresh_token:
            raise RuntimeError(
                "Stored token is invalid or expired without a refresh_token; "
                "re-authorize externally before starting the server."
            )
        creds.refresh(Request())
        token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds


def build_gmail_service() -> Any:
    """Build an authenticated Gmail v1 API client."""
    return build("gmail", "v1", credentials=load_credentials(), cache_discovery=False)


def build_calendar_service() -> Any:
    """Build an authenticated Google Calendar v3 API client."""
    return build(
        "calendar", "v3", credentials=load_credentials(), cache_discovery=False
    )

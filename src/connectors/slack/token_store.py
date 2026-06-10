"""
Token storage and refresh for the Slack connector.

Slack apps with token rotation enabled issue short-lived access tokens
(~12h) plus a refresh token. Each refresh returns a NEW refresh token,
and the old one is invalidated.
"""

import logging
import time

import requests

from .config import SlackConfig

logger = logging.getLogger("connectors.slack.tokens")


class TokenStore:
    """In-memory token store (the demo repo's stand-in for a real DB)."""

    def __init__(self):
        self._access_token: str | None = None
        self._refresh_token: str | None = None
        self._expires_at: float | None = None
        self._team_id: str | None = None

    def save_tokens(self, access_token, refresh_token, expires_in, team_id):
        self._access_token = access_token
        self._refresh_token = refresh_token
        self._expires_at = time.time() + expires_in if expires_in else None
        self._team_id = team_id

    def get_access_token(self) -> str:
        if self._needs_refresh():
            self._refresh()
        return self._access_token

    def _needs_refresh(self) -> bool:
        if self._expires_at is None:
            return False  # non-rotating token, never expires
        return time.time() > (
            self._expires_at - SlackConfig.TOKEN_REFRESH_MARGIN_SECONDS
        )

    def _refresh(self):
        resp = requests.post(
            SlackConfig.TOKEN_URL,
            data={
                "client_id": SlackConfig.CLIENT_ID,
                "client_secret": SlackConfig.CLIENT_SECRET,
                "grant_type": "refresh_token",
                "refresh_token": self._refresh_token,
            },
            timeout=SlackConfig.HTTP_TIMEOUT_SECONDS,
        )
        payload = resp.json()

        if not payload.get("ok"):
            logger.error("Slack token refresh failed: %s", payload.get("error"))
            raise RuntimeError(f"token_refresh_failed: {payload.get('error')}")

        self._access_token = payload["access_token"]
        self._expires_at = time.time() + payload.get("expires_in", 43200)

        # BUG (planted for demo): Slack rotates the refresh token on every
        # refresh, and the response includes the NEW refresh_token. We never
        # update self._refresh_token here, so the SECOND refresh attempt
        # reuses the old (now invalidated) token and fails with
        # `invalid_refresh_token`. This is the classic "auth works for ~12
        # hours then breaks" symptom described in the GitHub issue.
        # Fix: self._refresh_token = payload["refresh_token"]

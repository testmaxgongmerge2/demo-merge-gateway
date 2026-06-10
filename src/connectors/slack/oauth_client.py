"""
Slack OAuth 2.0 client.

Implements the standard OAuth v2 flow for the Slack connector:
  1. Build the authorization URL the user is redirected to.
  2. Exchange the returned `code` for an access token.
  3. Run a post-install health check to verify the connection.
"""

import logging
from urllib.parse import urlencode

import requests

from .config import SlackConfig
from .token_store import TokenStore

logger = logging.getLogger("connectors.slack.oauth")


class SlackOAuthError(Exception):
    """Raised when any step of the Slack OAuth flow fails."""


class SlackOAuthClient:
    def __init__(self, token_store: TokenStore | None = None):
        self.config = SlackConfig
        self.token_store = token_store or TokenStore()

    # ------------------------------------------------------------------
    # Step 1: authorization URL
    # ------------------------------------------------------------------
    def build_authorize_url(self, state: str) -> str:
        params = {
            "client_id": self.config.CLIENT_ID,
            "scope": ",".join(self.config.BOT_SCOPES),
            "redirect_uri": self.config.REDIRECT_URI,
            "state": state,
        }
        return f"{self.config.AUTHORIZE_URL}?{urlencode(params)}"

    # ------------------------------------------------------------------
    # Step 2: code -> token exchange
    # ------------------------------------------------------------------
    def exchange_code(self, code: str) -> dict:
        resp = requests.post(
            self.config.TOKEN_URL,
            data={
                "client_id": self.config.CLIENT_ID,
                "client_secret": self.config.CLIENT_SECRET,
                "code": code,
                # Must match the redirect_uri used in build_authorize_url
                # AND the one registered in the Slack App dashboard.
                "redirect_uri": self.config.REDIRECT_URI,
            },
            timeout=self.config.HTTP_TIMEOUT_SECONDS,
        )
        payload = resp.json()

        if not payload.get("ok"):
            # Common errors seen here: invalid_code, bad_redirect_uri,
            # invalid_client_id, bad_client_secret
            logger.error("Slack token exchange failed: %s", payload.get("error"))
            raise SlackOAuthError(f"token_exchange_failed: {payload.get('error')}")

        self.token_store.save_tokens(
            access_token=payload["access_token"],
            refresh_token=payload.get("refresh_token"),
            expires_in=payload.get("expires_in"),
            team_id=payload.get("team", {}).get("id"),
        )
        return payload

    # ------------------------------------------------------------------
    # Step 3: post-install health check
    # ------------------------------------------------------------------
    def health_check(self) -> bool:
        """Verify the new connection by listing the first page of channels.

        BUG (planted for demo): `conversations.list` requires the
        `channels:read` scope, but config.BOT_SCOPES only requests
        `chat:write` and `users:read`. The token exchange succeeds, then
        this call fails with `missing_scope`, so the connector setup is
        reported as a failed authentication.
        """
        token = self.token_store.get_access_token()
        resp = requests.get(
            "https://slack.com/api/conversations.list",
            headers={"Authorization": f"Bearer {token}"},
            params={"limit": 1},
            timeout=self.config.HTTP_TIMEOUT_SECONDS,
        )
        payload = resp.json()
        if not payload.get("ok"):
            logger.error("Slack health check failed: %s", payload.get("error"))
            return False
        return True

"""
Slack connector configuration.

Loads OAuth credentials and endpoint settings from environment variables
with sensible defaults for local development.
"""

import os


class SlackConfig:
    # OAuth app credentials (set in Slack App dashboard -> Basic Information)
    CLIENT_ID = os.getenv("SLACK_CLIENT_ID", "")
    CLIENT_SECRET = os.getenv("SLACK_CLIENT_SECRET", "")

    # OAuth endpoints
    AUTHORIZE_URL = "https://slack.com/oauth/v2/authorize"
    TOKEN_URL = "https://slack.com/api/oauth.v2.access"

    # BUG (planted for demo): this redirect URI is the local dev callback,
    # but the Slack App dashboard is configured with the production URL:
    #   https://gateway.merge-demo.dev/oauth/slack/callback
    # Slack rejects the token exchange when the redirect_uri doesn't match
    # exactly -> "bad_redirect_uri" error during oauth.v2.access.
    REDIRECT_URI = os.getenv(
        "SLACK_REDIRECT_URI",
        "http://localhost:3000/oauth/slack/callback",
    )

    # Scopes requested during the authorize step.
    # NOTE: the connector's post-install health check calls `conversations.list`,
    # which requires `channels:read` — see oauth_client.py for where this
    # mismatch surfaces.
    BOT_SCOPES = [
        "chat:write",
        "users:read",
    ]

    # Token settings
    TOKEN_REFRESH_MARGIN_SECONDS = 300  # refresh 5 min before expiry
    HTTP_TIMEOUT_SECONDS = 10

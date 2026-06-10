"""
Anthropic model provider.

Status:
  - claude-opus-4-5: supported (AGE-10, shipped)
  - claude-3-5-sonnet: IN PROGRESS (AGE-12) — see TODOs below
"""

import os

import requests

from .base import ModelProvider

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2023-06-01"


class AnthropicProvider(ModelProvider):
    name = "anthropic"

    supported_models = [
        "claude-opus-4-5",
        # TODO(AGE-12): add "claude-3-5-sonnet-20241022" once streaming
        # and token accounting below are finished.
    ]

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY", "")

    def complete(self, model: str, messages: list[dict], **kwargs) -> dict:
        self.validate_model(model)

        resp = requests.post(
            API_URL,
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": API_VERSION,
                "content-type": "application/json",
            },
            json={
                "model": model,
                "max_tokens": kwargs.get("max_tokens", 1024),
                "messages": messages,
            },
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        return {
            "provider": self.name,
            "model": model,
            "text": "".join(
                block["text"] for block in data["content"] if block["type"] == "text"
            ),
            "usage": data.get("usage", {}),
        }

    # ------------------------------------------------------------------
    # AGE-12: Claude 3.5 Sonnet support (work in progress)
    # ------------------------------------------------------------------
    # Remaining work before adding the model to supported_models:
    #   1. Streaming support (SSE) — gateway clients expect token streaming
    #      for interactive sessions; the blocking call above is fine for
    #      Opus batch workloads but not for Sonnet's latency profile.
    #   2. Per-model pricing entry in billing/usage_meter.py.
    #   3. Update routing weights so cheap/fast requests prefer Sonnet.
    def _stream_complete(self, model: str, messages: list[dict], **kwargs):
        raise NotImplementedError("AGE-12: streaming not yet implemented")

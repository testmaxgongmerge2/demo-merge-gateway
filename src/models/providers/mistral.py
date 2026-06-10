"""
Mistral model provider.

Status: IN PROGRESS (AGE-9)

The provider skeleton exists and is registered, but `complete()` is not
implemented yet — calls to any Mistral model currently raise. Auth and
the message format mapping are done; the remaining work is the request
plumbing and response normalization.
"""

import os

from .base import ModelProvider

API_URL = "https://api.mistral.ai/v1/chat/completions"


class MistralProvider(ModelProvider):
    name = "mistral"

    # Target models for AGE-9
    supported_models = [
        "mistral-large-latest",
        "mistral-small-latest",
    ]

    def __init__(self):
        self.api_key = os.getenv("MISTRAL_API_KEY", "")

    def complete(self, model: str, messages: list[dict], **kwargs) -> dict:
        self.validate_model(model)

        # TODO(AGE-9):
        #   - POST to API_URL with Bearer auth (OpenAI-compatible schema)
        #   - normalize response into the gateway's standard dict
        #   - add retry/backoff for 429s (Mistral rate limits are tight
        #     on the free tier we use in the sandbox)
        raise NotImplementedError(
            "AGE-9: Mistral support is in progress — complete() not wired up yet"
        )

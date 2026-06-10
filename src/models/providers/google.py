"""
Google model provider.

Status:
  - gemini-pro family: supported (AGE-11, shipped)
"""

import os

import requests

from .base import ModelProvider

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GoogleProvider(ModelProvider):
    name = "google"

    supported_models = [
        "gemini-pro",
        "gemini-1.5-pro",
    ]

    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY", "")

    def complete(self, model: str, messages: list[dict], **kwargs) -> dict:
        self.validate_model(model)

        # Convert OpenAI-style messages to Gemini "contents" format
        contents = [
            {
                "role": "user" if m["role"] == "user" else "model",
                "parts": [{"text": m["content"]}],
            }
            for m in messages
            if m["role"] != "system"
        ]

        resp = requests.post(
            f"{API_BASE}/{model}:generateContent",
            params={"key": self.api_key},
            json={
                "contents": contents,
                "generationConfig": {
                    "maxOutputTokens": kwargs.get("max_tokens", 1024),
                },
            },
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        return {
            "provider": self.name,
            "model": model,
            "text": data["candidates"][0]["content"]["parts"][0]["text"],
            "usage": data.get("usageMetadata", {}),
        }

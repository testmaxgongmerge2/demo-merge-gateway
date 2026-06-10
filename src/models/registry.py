"""
Model registry for the AgentForge gateway.

Routes incoming completion requests to the right provider based on the
requested model ID.

Provider status (mirrors the Linear board, project "Merge Gateway"):
  ✅ AGE-10  Anthropic Opus 4.5          — shipped
  ✅ AGE-11  Google Gemini Pro models    — shipped
  🟡 AGE-12  Anthropic Claude 3.5 Sonnet — in progress (streaming pending)
  🟡 AGE-9   Mistral models              — in progress (stub raises)
  ⬜ AGE-15  Meta Llama 3.2 models       — backlog, no provider yet
  ⬜ AGE-14  xAI Grok-2                  — backlog, no provider yet
  ⬜ AGE-13  Cohere Command R+           — backlog, no provider yet
"""

from .providers.anthropic import AnthropicProvider
from .providers.base import ModelProvider, UnsupportedModelError
from .providers.google import GoogleProvider
from .providers.mistral import MistralProvider

_PROVIDERS: list[ModelProvider] = [
    AnthropicProvider(),
    GoogleProvider(),
    MistralProvider(),
    # AGE-15 / AGE-14 / AGE-13: Meta, xAI, and Cohere providers do not
    # exist yet. Requests for those models fall through to the error below.
]


def get_provider(model: str) -> ModelProvider:
    for provider in _PROVIDERS:
        if provider.supports(model):
            return provider
    raise UnsupportedModelError(
        f"No provider registered for model '{model}'. "
        f"Known providers: {[p.name for p in _PROVIDERS]}"
    )


def complete(model: str, messages: list[dict], **kwargs) -> dict:
    """Main gateway entrypoint: route a completion to the right provider."""
    provider = get_provider(model)
    return provider.complete(model, messages, **kwargs)


def list_supported_models() -> dict[str, list[str]]:
    """Return {provider_name: [model_ids]} for the /models endpoint."""
    return {p.name: p.supported_models for p in _PROVIDERS}

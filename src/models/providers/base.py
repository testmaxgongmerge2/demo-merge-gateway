"""
Base class for model providers in the AgentForge gateway.

Each provider (Anthropic, Google, Mistral, ...) implements this interface
so the gateway can route completion requests uniformly.
"""

from abc import ABC, abstractmethod


class ModelProvider(ABC):
    """Interface every model provider must implement."""

    #: Provider slug used in routing, e.g. "anthropic"
    name: str = ""

    #: Model IDs this provider currently supports
    supported_models: list[str] = []

    @abstractmethod
    def complete(self, model: str, messages: list[dict], **kwargs) -> dict:
        """Run a chat completion and return a normalized response dict."""

    def supports(self, model: str) -> bool:
        return model in self.supported_models

    def validate_model(self, model: str) -> None:
        if not self.supports(model):
            raise UnsupportedModelError(
                f"Model '{model}' is not supported by provider '{self.name}'. "
                f"Supported: {self.supported_models}"
            )


class UnsupportedModelError(Exception):
    """Raised when a completion request targets an unregistered model."""

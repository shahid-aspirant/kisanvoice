"""Provider registry. To add a provider: subclass Provider, register it here."""
from .anthropic import AnthropicProvider
from .base import Provider, ProviderError
from .openai_compatible import OpenAICompatibleProvider

REGISTRY = {p.name: p for p in (OpenAICompatibleProvider, AnthropicProvider)}


def get_provider(name):
    cls = REGISTRY.get(name)
    if cls is None:
        raise ProviderError(
            "Unknown AI_PROVIDER '%s'. Available: %s." % (name, ", ".join(sorted(REGISTRY))))
    return cls()

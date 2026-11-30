"""Environment-driven settings. Read at call time so tests/overrides work."""
import os

NOT_CONFIGURED = (
    "AI service is not configured. Please add your API key to enable live AI "
    "responses. You can continue exploring demo mode."
)

PROVIDER_DEFAULTS = {
    # (base_url, model) - override with AI_BASE_URL / AI_MODEL. Verify model names
    # against your provider's current docs; they change over time.
    "openai_compatible": ("https://generativelanguage.googleapis.com/v1beta/openai", "gemini-2.5-flash"),
    "anthropic": ("https://api.anthropic.com", "claude-sonnet-5-5"),
}


def get_settings():
    provider = os.getenv("AI_PROVIDER", "").strip().lower() or "openai_compatible"
    base_default, model_default = PROVIDER_DEFAULTS.get(provider, ("", ""))
    return {
        "provider": provider,
        "api_key": os.getenv("AI_API_KEY", "").strip(),
        "model": os.getenv("AI_MODEL", "").strip() or model_default,
        "base_url": os.getenv("AI_BASE_URL", "").strip() or base_default,
    }


def is_configured(settings=None):
    s = settings or get_settings()
    key = s["api_key"].lower()
    if not key or key.startswith(("your_", "your-", "placeholder", "changeme")):
        return False
    return bool(s["base_url"] and s["model"])


def default_mode(settings=None):
    pref = os.getenv("DEFAULT_MODE", "auto").strip().lower()
    if pref in ("demo", "live"):
        return pref
    return "live" if is_configured(settings) else "demo"

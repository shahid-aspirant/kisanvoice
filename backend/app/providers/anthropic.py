from .base import Provider, ProviderError, post_json


class AnthropicProvider(Provider):
    name = "anthropic"

    def chat(self, system, messages, settings):
        url = settings["base_url"].rstrip("/") + "/v1/messages"
        body = {"model": settings["model"], "max_tokens": 700, "system": system,
                "temperature": 0.3, "messages": messages}
        data = post_json(url, body, {"x-api-key": settings["api_key"],
                                     "anthropic-version": "2023-06-01"})
        try:
            return "".join(b.get("text", "") for b in data["content"]).strip()
        except (KeyError, TypeError, AttributeError):
            raise ProviderError("The AI service sent an unexpected response. Please try again.")

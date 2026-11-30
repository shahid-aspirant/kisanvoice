from .base import Provider, ProviderError, post_json


class OpenAICompatibleProvider(Provider):
    """Works with any /chat/completions API (OpenAI, Gemini's OpenAI endpoint, Groq, ...)."""
    name = "openai_compatible"

    def chat(self, system, messages, settings):
        url = settings["base_url"].rstrip("/") + "/chat/completions"
        body = {
            "model": settings["model"],
            "messages": [{"role": "system", "content": system}] + messages,
            "temperature": 0.3,
            "max_tokens": 700,
        }
        data = post_json(url, body, {"Authorization": "Bearer " + settings["api_key"]})
        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, AttributeError, TypeError):
            raise ProviderError("The AI service sent an unexpected response. Please try again.")

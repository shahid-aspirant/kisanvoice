import json
import socket
import urllib.error
import urllib.request


class ProviderError(Exception):
    """Carries a message that is safe to show to the farmer/user."""

    def __init__(self, user_message):
        super().__init__(user_message)
        self.user_message = user_message


class Provider:
    name = "base"

    def chat(self, system, messages, settings):
        """Return the assistant reply text. `messages` = [{role, content}]."""
        raise NotImplementedError


def post_json(url, body, headers, timeout=45):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise ProviderError("The AI provider rejected the API key. Please check AI_API_KEY.")
        if e.code == 429:
            raise ProviderError("The AI service is busy or the usage limit was reached. Please try again shortly.")
        raise ProviderError("The AI service returned an error. Please try again later or use demo mode.")
    except (urllib.error.URLError, socket.timeout, TimeoutError):
        raise ProviderError("Could not reach the AI service. Please check the internet connection and try again.")
    except ValueError:
        raise ProviderError("The AI service sent an unreadable response. Please try again.")

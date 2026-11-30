from . import config, demo, knowledge, prompts, verify
from .providers import get_provider

MAX_MESSAGES = 30
MAX_CHARS = 2000


class ValidationError(Exception):
    pass


def validate(payload):
    if not isinstance(payload, dict):
        raise ValidationError("Request must be a JSON object.")
    language = payload.get("language", "en")
    mode = payload.get("mode", "demo")
    if language not in ("en", "te"):
        raise ValidationError("language must be 'en' or 'te'.")
    if mode not in ("demo", "live"):
        raise ValidationError("mode must be 'demo' or 'live'.")
    raw = payload.get("messages")
    if not isinstance(raw, list) or not raw:
        raise ValidationError("messages must be a non-empty list.")
    msgs = []
    for m in raw[-MAX_MESSAGES:]:
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") \
                or not isinstance(m.get("content"), str):
            raise ValidationError("Each message needs a role (user/assistant) and text content.")
        text = m["content"].strip()
        if len(text) > MAX_CHARS:
            raise ValidationError("A message is too long.")
        if text:
            msgs.append({"role": m["role"], "content": text})
    while msgs and msgs[0]["role"] != "user":
        msgs.pop(0)
    if not msgs or msgs[-1]["role"] != "user":
        raise ValidationError("The last message must be a non-empty user message.")
    return msgs, language, mode


def process_chat(payload, settings=None):
    """Returns (http_status, body)."""
    msgs, language, mode = validate(payload)
    if mode == "demo":
        return 200, demo.respond(msgs, language)
    settings = settings or config.get_settings()
    if not config.is_configured(settings):
        return 503, {"error": {"code": "ai_not_configured", "message": config.NOT_CONFIGURED}}
    entries = knowledge.retrieve(msgs, language)
    system = prompts.build_system_prompt(language, entries)
    raw = get_provider(settings["provider"]).chat(system, msgs, settings)
    reply, flags = verify.verify_reply(raw, entries, language)
    return 200, {"reply": reply, "demo": False, "flags": flags,
                 "sources": [knowledge.citation(e) for e in entries]}

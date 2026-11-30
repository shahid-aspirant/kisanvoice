"""Server-side speech adapters (extension point).

The MVP uses the browser's Web Speech API for speech-to-text and text-to-speech.
Browser support for Telugu varies, so to add a server-side provider implement these
interfaces, register an endpoint in server.py (e.g. POST /api/stt, /api/tts) and
have the frontend use it when the browser lacks support.
"""


class SpeechToText:
    def transcribe(self, audio_bytes, mime_type, language):  # pragma: no cover
        raise NotImplementedError


class TextToSpeech:
    def synthesize(self, text, language):  # pragma: no cover
        raise NotImplementedError

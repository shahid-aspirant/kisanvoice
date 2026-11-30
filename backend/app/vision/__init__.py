"""Image-based crop analysis (NOT part of the MVP; extension point).

Planned: accept `attachments` (images) on /api/chat, pass them to a multimodal
provider via Provider.chat (message content parts), and ground the output with
the same knowledge + verification pipeline.
"""


class CropImageAnalyzer:
    def analyze(self, image_bytes, mime_type, language):  # pragma: no cover
        raise NotImplementedError("Image analysis is planned for a future version.")

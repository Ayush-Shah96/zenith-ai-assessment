class VoiceService:
    """
    Business-layer boundary for Google Cloud Speech-to-Text and Text-to-Speech.

    Voice uses the same intent/tool path as text. This service is intentionally
    provider-isolated so the application does not duplicate business logic.
    """

    def transcribe(self, audio_bytes: bytes, mime_type: str):
        raise NotImplementedError(
            "Connect Google Cloud Speech-to-Text here for production voice input."
        )

    def synthesize(self, text: str, language_code: str = "en-IN"):
        raise NotImplementedError(
            "Connect Google Cloud Text-to-Speech here for production voice output."
        )

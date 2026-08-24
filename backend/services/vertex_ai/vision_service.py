from .gemini_service import GeminiService, GeminiServiceError


class VisionService:
    def analyze_image(self, image_bytes: bytes, mime_type: str, prompt: str):
        try:
            from google.genai import types
        except ImportError as exc:
            raise GeminiServiceError(
                'google-genai is required for image analysis.'
            ) from exc

        gemini = GeminiService()

        try:
            response = gemini.client.models.generate_content(
                model=gemini.model_name,
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type=mime_type,
                    ),
                    prompt,
                ],
            )
        except Exception as exc:
            raise GeminiServiceError(
                f'Gemini image analysis failed: {exc}'
            ) from exc

        return {
            'text': response.text or '',
            'model': gemini.model_name,
        }

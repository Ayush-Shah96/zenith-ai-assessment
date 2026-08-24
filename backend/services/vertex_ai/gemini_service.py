from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from django.conf import settings


@dataclass
class GeminiResult:
    text: str
    model: str
    raw: Any = None


class GeminiServiceError(RuntimeError):
    """User-safe AI service configuration/provider error."""


class GeminiService:
    """Small provider adapter for Google Gen AI on Vertex AI."""

    def __init__(self):
        try:
            from google import genai
        except ImportError as exc:
            raise GeminiServiceError(
                'google-genai is not installed. Run: pip install -r requirements.txt'
            ) from exc

        project = settings.GOOGLE_CLOUD_PROJECT
        location = settings.GOOGLE_CLOUD_LOCATION
        use_vertex = settings.GOOGLE_GENAI_USE_VERTEXAI

        if not project:
            raise GeminiServiceError(
                'GOOGLE_CLOUD_PROJECT is not configured in backend/.env.'
            )

        self.model_name = settings.GEMINI_MODEL

        try:
            if use_vertex:
                self.client = genai.Client(
                    vertexai=True,
                    project=project,
                    location=location,
                )
            else:
                self.client = genai.Client()
        except Exception as exc:
            raise GeminiServiceError(
                f'Could not initialize the Vertex AI client: {exc}'
            ) from exc

    def generate(self, prompt: str) -> GeminiResult:
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
        except Exception as exc:
            raise GeminiServiceError(
                f'Gemini request failed: {exc}'
            ) from exc

        return GeminiResult(
            text=response.text or '',
            model=self.model_name,
            raw=response,
        )

    def generate_json(self, prompt: str) -> dict:
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={'response_mime_type': 'application/json'},
            )
        except Exception as exc:
            raise GeminiServiceError(
                f'Gemini JSON request failed: {exc}'
            ) from exc

        try:
            return json.loads(response.text or '{}')
        except json.JSONDecodeError as exc:
            raise GeminiServiceError(
                'Gemini returned invalid JSON.'
            ) from exc

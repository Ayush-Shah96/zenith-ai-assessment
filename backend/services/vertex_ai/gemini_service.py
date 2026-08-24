from __future__ import annotations
import json
import os
from dataclasses import dataclass
from typing import Any

@dataclass
class GeminiResult:
    text: str
    model: str
    raw: Any = None

class GeminiService:
    """
    Thin adapter around the Google Gen AI SDK.

    This class deliberately refuses to return fabricated answers when cloud
    credentials or project configuration are missing.
    """

    def __init__(self):
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.client = None

        try:
            from google import genai
        except ImportError:
            raise RuntimeError(
                "google-genai is not installed. Install backend/requirements.txt."
            )

        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
        use_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "True").lower() == "true"

        if not project:
            raise RuntimeError(
                "GOOGLE_CLOUD_PROJECT is not configured. AI functionality is disabled."
            )

        if use_vertex:
            self.client = genai.Client(vertexai=True, project=project, location=location)
        else:
            self.client = genai.Client()

    def generate(self, prompt: str) -> GeminiResult:
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
        )
        return GeminiResult(text=response.text or "", model=self.model_name, raw=response)

    def generate_json(self, prompt: str) -> dict:
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        text = response.text or "{}"
        return json.loads(text)

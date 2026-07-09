"""
gemini_client.py

Compatibility wrapper that keeps the same interface while using
OpenRouter instead of Gemini.
"""

import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class GeminiClientError(Exception):
    """Raised when the LLM client fails."""
    pass


class GeminiClient:
    """
    Compatible replacement for the previous Gemini client.

    app.py does NOT need to change.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "tencent/hy3:free",
    ) -> None:

        resolved_key = api_key or os.getenv("OPENROUTER_API_KEY")

        if not resolved_key:
            raise GeminiClientError(
                "OPENROUTER_API_KEY is missing in the .env file."
            )

        self.model = model

        try:
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=resolved_key,
            )
        except Exception as exc:
            raise GeminiClientError(
                f"Failed to initialize OpenRouter client: {exc}"
            ) from exc

    def generate_content(self, prompt: str) -> str:

        if not prompt.strip():
            raise GeminiClientError("Prompt cannot be empty.")

        try:

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                temperature=0.3,
            )

            return response.choices[0].message.content.strip()

        except Exception as exc:
            raise GeminiClientError(
                f"OpenRouter API call failed: {exc}"
            ) from exc
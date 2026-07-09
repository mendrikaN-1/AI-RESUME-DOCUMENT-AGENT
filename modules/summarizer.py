"""
summarizer.py

Generates professional summaries and action item lists from document text
using the GeminiClient.
"""

from typing import Optional
from modules.gemini_client import GeminiClient, GeminiClientError


class SummarizerError(Exception):
    """Raised when summarization or action item extraction fails."""
    pass


class Summarizer:
    """
    Provides summarization and action-item extraction capabilities
    built on top of a GeminiClient instance.
    """

    def __init__(self, client: Optional[GeminiClient] = None) -> None:
        """
        Initialize the Summarizer.

        Args:
            client: An optional pre-configured GeminiClient. If not provided,
                    a new GeminiClient instance is created using environment settings.

        Raises:
            SummarizerError: If the GeminiClient cannot be initialized.
        """
        try:
            self.client = client or GeminiClient()
        except GeminiClientError as exc:
            raise SummarizerError(f"Failed to initialize Gemini client: {exc}") from exc

    def generate_summary(self, text: str, max_words: int = 200) -> str:
        """
        Generate a professional summary of the given text.

        Args:
            text: The source document text.
            max_words: Approximate maximum word count for the summary.

        Returns:
            str: The generated summary.

        Raises:
            SummarizerError: If the input text is empty or generation fails.
        """
        if not text or not text.strip():
            raise SummarizerError("Cannot summarize empty text.")

        prompt = (
            "You are a professional business assistant. "
            f"Summarize the following document in a clear, concise, and professional manner. "
            f"Keep it under {max_words} words.\n\n"
            f"Document:\n{text}"
        )

        try:
            return self.client.generate_content(prompt)
        except GeminiClientError as exc:
            raise SummarizerError(f"Summary generation failed: {exc}") from exc

    def extract_action_items(self, text: str) -> str:
        """
        Extract key action items from the given text.

        Args:
            text: The source document text.

        Returns:
            str: A bullet-point list of action items.

        Raises:
            SummarizerError: If the input text is empty or generation fails.
        """
        if not text or not text.strip():
            raise SummarizerError("Cannot extract action items from empty text.")

        prompt = (
            "Extract the key action items from the following document. "
            "Return them as a clear bullet-point list. "
            "If there are no explicit action items, infer the most relevant next steps.\n\n"
            f"Document:\n{text}"
        )

        try:
            return self.client.generate_content(prompt)
        except GeminiClientError as exc:
            raise SummarizerError(f"Action item extraction failed: {exc}") from exc
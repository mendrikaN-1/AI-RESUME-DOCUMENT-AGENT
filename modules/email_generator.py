"""
email_generator.py

Generates professional emails from document text using the GeminiClient.
"""

from typing import Optional
from modules.gemini_client import GeminiClient, GeminiClientError


class EmailGeneratorError(Exception):
    """Raised when email generation fails."""
    pass


class EmailGenerator:
    """
    Generates professional email drafts from document content
    using a GeminiClient instance.
    """

    def __init__(self, client: Optional[GeminiClient] = None) -> None:
        """
        Initialize the EmailGenerator.

        Args:
            client: An optional pre-configured GeminiClient. If not provided,
                    a new GeminiClient instance is created using environment settings.

        Raises:
            EmailGeneratorError: If the GeminiClient cannot be initialized.
        """
        try:
            self.client = client or GeminiClient()
        except GeminiClientError as exc:
            raise EmailGeneratorError(f"Failed to initialize Gemini client: {exc}") from exc

    def generate_email(
        self,
        text: str,
        recipient_name: str = "Team",
        sender_name: str = "AI Document Agent",
    ) -> str:
        """
        Generate a professional email summarizing the given document.

        Args:
            text: The source document text.
            recipient_name: Name to address the email to.
            sender_name: Name to sign the email with.

        Returns:
            str: The generated email, including subject line, greeting,
                 summary, action items, and closing.

        Raises:
            EmailGeneratorError: If the input text is empty or generation fails.
        """
        if not text or not text.strip():
            raise EmailGeneratorError("Cannot generate an email from empty text.")

        prompt = (
            "Write a professional email summarizing the following document. "
            "The email must include:\n"
            "- A subject line\n"
            f"- A greeting addressed to '{recipient_name}'\n"
            "- A concise summary of the document\n"
            "- The key action items as a bullet-point list\n"
            f"- A professional closing signed by '{sender_name}'\n\n"
            f"Document:\n{text}"
        )

        try:
            return self.client.generate_content(prompt)
        except GeminiClientError as exc:
            raise EmailGeneratorError(f"Email generation failed: {exc}") from exc
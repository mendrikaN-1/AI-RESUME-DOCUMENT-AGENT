"""
config.py

Centralized configuration loader for AI Document Agent.
Loads environment variables and exposes them as constants.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class ConfigError(Exception):
    """Raised when a required configuration value is missing."""
    pass


class Config:
    """
    Holds application-wide configuration values loaded from environment variables.
    """

    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    N8N_WEBHOOK_URL: str = os.getenv("N8N_WEBHOOK_URL", "")

    @classmethod
    def validate(cls) -> None:
        """
        Validate that required configuration values are present.

        Raises:
            ConfigError: If a required environment variable is missing.
        """
        missing: list[str] = []

        if not cls.GEMINI_API_KEY:
            missing.append("GEMINI_API_KEY")
        if not cls.N8N_WEBHOOK_URL:
            missing.append("N8N_WEBHOOK_URL")

        if missing:
            raise ConfigError(
                f"Missing required environment variable(s): {', '.join(missing)}. "
                "Please check your .env file."
            )


config = Config()
"""
n8n_sender.py

Sends generated data to a manually configured n8n Webhook.
"""

import os
from typing import Any, Dict
import requests
from dotenv import load_dotenv

load_dotenv()


class N8nSenderError(Exception):
    """Raised when sending data to the n8n webhook fails."""
    pass


def send_to_n8n(data: Dict[str, Any], webhook_url: str = None, timeout: int = 15) -> Dict[str, Any]:
    """
    Send a JSON payload to an n8n Webhook URL.

    Args:
        data: The payload to send (must be JSON-serializable).
        webhook_url: Optional webhook URL. If not provided, reads from N8N_WEBHOOK_URL env var.
        timeout: Request timeout in seconds.

    Returns:
        dict: A summary of the response, e.g. {"status_code": 200, "response_text": "..."}

    Raises:
        N8nSenderError: If the webhook URL is missing or the request fails.
    """
    resolved_url = webhook_url or os.getenv("N8N_WEBHOOK_URL")

    if not resolved_url:
        raise N8nSenderError(
            "N8N_WEBHOOK_URL is missing. Please set it in your .env file."
        )

    if not isinstance(data, dict):
        raise N8nSenderError("Data payload must be a dictionary.")

    try:
        response = requests.post(resolved_url, json=data, timeout=timeout)
    except requests.exceptions.RequestException as exc:
        raise N8nSenderError(f"Failed to reach n8n webhook: {exc}") from exc

    if response.status_code >= 400:
        raise N8nSenderError(
            f"n8n webhook returned an error: {response.status_code} - {response.text}"
        )

    return {
        "status_code": response.status_code,
        "response_text": response.text,
    }
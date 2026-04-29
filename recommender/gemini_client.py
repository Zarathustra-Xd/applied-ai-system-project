from __future__ import annotations

import os

from dotenv import load_dotenv
from google import genai

DEFAULT_MODEL_NAME = "gemini-2.0-flash"


def get_gemini_client(api_key: str | None = None):
    """Return a configured google-genai client using GEMINI_API_KEY from .env."""
    load_dotenv()

    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing GEMINI_API_KEY. Set GEMINI_API_KEY in your .env file or environment variables."
        )

    try:
        return genai.Client(api_key=api_key)
    except Exception as error:
        raise RuntimeError(
            "Unable to initialize the configured Gemini client. "
            "Check that GEMINI_API_KEY is valid and that the Gemini service is reachable."
        ) from error

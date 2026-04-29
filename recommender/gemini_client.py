from __future__ import annotations

import os

from dotenv import load_dotenv
import google.generativeai as genai

DEFAULT_MODEL_NAME = "gemini-1.5-flash"


def get_gemini_client(api_key: str | None = None):
    """Return a configured google-generativeai client using GEMINI_API_KEY from .env."""
    load_dotenv()

    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing GEMINI_API_KEY. Set GEMINI_API_KEY in your .env file or environment variables."
        )

    try:
        genai.configure(api_key=api_key)
    except Exception as error:
        raise RuntimeError(
            "Failed to configure the google-generativeai client. "
            "Verify that GEMINI_API_KEY is correct and that google-generativeai is installed."
        ) from error

    try:
        return genai.get_default_generative_client()
    except Exception as error:
        raise RuntimeError(
            "Unable to initialize the configured Gemini client. "
            "Check that GEMINI_API_KEY is valid and that the Gemini service is reachable."
        ) from error

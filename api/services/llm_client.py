"""Anthropic API client wrapper with error handling and retries."""

import json
import logging
import os
import time

import anthropic

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-4-20250514"
DEFAULT_TIMEOUT = 120  # seconds
DEFAULT_MAX_TOKENS = 4096
MAX_RETRIES = 1


def get_model() -> str:
    return os.getenv("LLM_MODEL", DEFAULT_MODEL)


def get_timeout() -> int:
    try:
        return int(os.getenv("LLM_TIMEOUT", str(DEFAULT_TIMEOUT)))
    except ValueError:
        return DEFAULT_TIMEOUT


def call_llm(
    *,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> str:
    """Call the Anthropic API and return the text response.

    Raises:
        ValueError: If the API key is missing or empty.
        anthropic.APIError: If the API call fails after retries.
        RuntimeError: If the response cannot be parsed.
    """
    if not api_key:
        raise ValueError("Anthropic API key is required")

    client = anthropic.Anthropic(
        api_key=api_key,
        timeout=get_timeout(),
    )

    last_error: Exception | None = None
    for attempt in range(1 + MAX_RETRIES):
        try:
            response = client.messages.create(
                model=get_model(),
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            # Extract text from the response
            text_blocks = [
                block.text for block in response.content if block.type == "text"
            ]
            if not text_blocks:
                raise RuntimeError("LLM returned no text content")
            return text_blocks[0]

        except anthropic.RateLimitError as e:
            last_error = e
            if attempt < MAX_RETRIES:
                wait = 2 ** (attempt + 1)
                logger.warning("Rate limited, retrying in %ds (attempt %d)", wait, attempt + 1)
                time.sleep(wait)
            else:
                raise

        except anthropic.APIStatusError as e:
            last_error = e
            logger.error("API error (status %d): %s", e.status_code, e.message)
            raise

    # Should not reach here, but just in case
    raise last_error  # type: ignore[misc]


def call_llm_json(
    *,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> dict | list:
    """Call the LLM and parse the response as JSON.

    The LLM is instructed to return JSON, but we handle cases where the
    response includes markdown code fences or extra text.

    Raises:
        ValueError: If the response cannot be parsed as JSON.
    """
    raw = call_llm(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        api_key=api_key,
        max_tokens=max_tokens,
    )
    return parse_json_response(raw)


def parse_json_response(raw: str) -> dict | list:
    """Parse a JSON response from the LLM, handling markdown fences."""
    text = raw.strip()

    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first line (```json or ```) and last line (```)
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        text = "\n".join(lines).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {e}\nRaw: {raw[:500]}") from e

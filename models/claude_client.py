import os

from anthropic import Anthropic

from config import ANTHROPIC_MAX_TOKENS, ANTHROPIC_MODEL, ANTHROPIC_TEMPERATURE


def call_claude(prompt: str, max_tokens: int | None = None) -> str:
    """
    Call Anthropic Claude and return text. Missing keys and API failures are
    converted to strings so graph nodes can continue and record errors.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "ERROR: ANTHROPIC_API_KEY is not set."

    try:
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=max_tokens or ANTHROPIC_MAX_TOKENS,
            temperature=ANTHROPIC_TEMPERATURE,
            messages=[{"role": "user", "content": prompt}],
        )
        parts = []
        for block in response.content:
            text = getattr(block, "text", None)
            if text:
                parts.append(text)
        return "\n".join(parts).strip() or "ERROR: Claude returned an empty response."
    except Exception as exc:
        return f"ERROR: Claude request failed: {exc}"

"""Wrapped Anthropic client with model router and cost logging."""
import logging
from anthropic import Anthropic
from src.config import settings

log = logging.getLogger(__name__)
_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def call(model: str, system: str, user: str, max_tokens: int = 2048) -> tuple[str, dict]:
    """Returns (text, usage_dict). Logs cost estimate."""
    resp = _client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    text = resp.content[0].text
    usage = {
        "input_tokens": resp.usage.input_tokens,
        "output_tokens": resp.usage.output_tokens,
        "model": model,
    }
    log.info("anthropic call model=%s in=%d out=%d", model, usage["input_tokens"], usage["output_tokens"])
    return text, usage


def haiku(system: str, user: str, max_tokens: int = 1024) -> tuple[str, dict]:
    return call(settings.MODEL_HAIKU, system, user, max_tokens)


def sonnet(system: str, user: str, max_tokens: int = 2048) -> tuple[str, dict]:
    return call(settings.MODEL_SONNET, system, user, max_tokens)


def opus(system: str, user: str, max_tokens: int = 4096) -> tuple[str, dict]:
    return call(settings.MODEL_OPUS, system, user, max_tokens)

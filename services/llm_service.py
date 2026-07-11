"""
LLM Service — a thin wrapper around the OpenAI API.

If OPENAI_API_KEY is not configured, every method transparently falls back
to a rule-based / heuristic implementation so the whole pipeline still
runs end-to-end for demos, grading, or offline development.
"""
import sys
import json
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import OPENAI_API_KEY, OPENAI_MODEL, LLM_ENABLED

_client = None
if LLM_ENABLED:
    try:
        from openai import OpenAI
        _client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception:
        _client = None


def is_live() -> bool:
    """Whether real LLM calls are active (vs. offline heuristic mode)."""
    return _client is not None


def complete(system_prompt: str, user_prompt: str, json_mode: bool = False, temperature: float = 0.3) -> str:
    """
    Call the LLM with a system + user prompt. Returns raw text.
    Raises if called without a live client — callers should check is_live()
    first, or use complete_or_none() for a safe fallback path.
    """
    if _client is None:
        raise RuntimeError("LLM client not configured — running in offline mode.")

    kwargs = dict(
        model=OPENAI_MODEL,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    resp = _client.chat.completions.create(**kwargs)
    return resp.choices[0].message.content


def complete_or_none(system_prompt: str, user_prompt: str, json_mode: bool = False):
    """Same as complete(), but returns None instead of raising when offline."""
    if not is_live():
        return None
    try:
        return complete(system_prompt, user_prompt, json_mode=json_mode)
    except Exception as e:
        print(f"[llm_service] LLM call failed, falling back to offline mode: {e}")
        return None


def safe_json_parse(text: str, default: dict) -> dict:
    """Parse a JSON string from the LLM, stripping markdown fences if present."""
    if not text:
        return default
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1) if cleaned.startswith("json") else cleaned
    try:
        return json.loads(cleaned)
    except Exception:
        return default

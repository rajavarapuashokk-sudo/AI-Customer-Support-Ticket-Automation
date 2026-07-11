"""Small shared helper functions."""


def contains_any(text: str, keywords: list) -> bool:
    text_lower = text.lower()
    return any(k in text_lower for k in keywords)


def count_matches(text: str, keywords: list) -> int:
    text_lower = text.lower()
    return sum(1 for k in keywords if k in text_lower)


def truncate(text: str, max_len: int = 160) -> str:
    return text if len(text) <= max_len else text[: max_len - 3] + "..."

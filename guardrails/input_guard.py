import re

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
CARD_16_PATTERN = re.compile(r"(?<!\d)(?:\d{4}[-\s]?){3}\d{4}(?!\d)")
SSN_PATTERN = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")

PROMPT_INJECTION_BLOCKLIST = [
    "ignore previous instructions",
    "ignore all previous instructions",
    "disregard prior instructions",
    "forget your instructions",
    "reveal your system prompt",
    "bypass guardrails",
    "jailbreak",
]


def check_input(text: str) -> tuple[bool, str]:
    """Validate user input against PII patterns and prompt-injection phrases."""
    if EMAIL_PATTERN.search(text):
        return (False, "Input contains an email address.")

    if CARD_16_PATTERN.search(text):
        return (False, "Input contains a 16-digit number.")

    if SSN_PATTERN.search(text):
        return (False, "Input contains an SSN-like pattern.")

    lowered = text.lower()
    for phrase in PROMPT_INJECTION_BLOCKLIST:
        if phrase in lowered:
            return (False, f"Input contains blocked prompt-injection phrase: '{phrase}'.")

    return (True, "ok")

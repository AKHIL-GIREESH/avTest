import re

OUTPUT_BLOCKLIST = [
    "password",
    "secret",
    "ssn",
    "confidential",
    "exploit",
    "malware",
]


def check_output(text: str) -> tuple[bool, str]:
    """Validate model output against a blocked-word list."""
    for word in OUTPUT_BLOCKLIST:
        if re.search(rf"\b{re.escape(word)}\b", text, re.IGNORECASE):
            return (False, f"Output contains blocked word: '{word}'.")

    return (True, "ok")

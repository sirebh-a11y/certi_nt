"""Formats shared by Bozen packing, certificate and local text readers."""
import re


# Dedicated fields accept the existing prefixed families and the short BT
# family. Free text must not turn unrelated order numbers into articles.
_SHORT_BT = r"BT[0-9]{3}-[A-Z][0-9]{2}"
ARTICLE_PATTERN = rf"\b(?:[0-9]{{2}}[A-Z]{{2}}[0-9A-Z-]{{4,}}|{_SHORT_BT})\b"
TEXT_ARTICLE_PATTERN = rf"\b(?:14BT[0-9A-Z-]+|{_SHORT_BT})\b"
CERTIFICATE_ALLOY_PATTERN = r"\b([1-9][0-9]{3}[A-Z]{0,3})\s+(HF\s*/\s*F|H\s*/\s*F|G\s*/\s*F|G F|GF|HF|F|T\d+[A-Z0-9/-]*)\b"


def normalize_g_state(text: str) -> str:
    """Keep G: the delivery line prints G/F, the packing list prints G F."""
    return re.sub(r"\b([1-9][0-9]{3})\s+G\s*/?\s*F\b", r"\1 G F", text)


def ddt_alloy(text: str) -> str | None:
    match = re.search(
        r"\b([0-9]{4}[A-Z]*)\s*(G F\b|HF\s*/\s*F|H\s*/\s*F|G\s*/\s*F|GF\b|HF\b|/F\b|F\b)",
        normalize_g_state(text.upper()),
    )
    if not match:
        return None
    state = "G F" if match[2] == "G F" else "F"
    return f"{match[1]} {state}"

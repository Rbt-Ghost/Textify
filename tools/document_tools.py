import re
from collections.abc import Callable

from tools.regex_patterns import PATTERNS


def _extract(pattern_name: str, text: str) -> list[str]:
    pattern = PATTERNS[pattern_name]
    return list(dict.fromkeys(match.group(0).strip() for match in pattern.finditer(text)))


def extract_emails(text: str) -> list[str]:
    return _extract("email", text)


def extract_phone_numbers(text: str) -> list[str]:
    return _extract("phone", text)


def extract_dates(text: str) -> list[str]:
    return _extract("date", text)


def extract_urls(text: str) -> list[str]:
    return [url.rstrip(".,;:!?)]}") for url in _extract("url", text)]


def extract_numeric_ids(text: str) -> list[str]:
    return _extract("numeric_id", text)


def extract_cuis(text: str) -> list[str]:
    return _extract("cui", text)


def extract_invoice_numbers(text: str) -> list[str]:
    return _extract("invoice_number", text)


def extract_money_amounts(text: str) -> list[str]:
    return _extract("money", text)


def find_sentences(text: str, keyword: str) -> list[str]:
    if not keyword.strip():
        raise ValueError("keyword must not be empty")
    sentences = re.split(r"(?<=[.!?])\s+|\r?\n+", text.strip())
    pattern = re.compile(rf"(?<!\w){re.escape(keyword.strip())}(?!\w)", re.IGNORECASE)
    return [sentence.strip() for sentence in sentences if pattern.search(sentence)]


CATEGORY_EXTRACTORS: dict[str, Callable[[str], list[str]]] = {
    "email": extract_emails,
    "phone": extract_phone_numbers,
    "date": extract_dates,
    "url": extract_urls,
    "numeric_id": extract_numeric_ids,
    "cui": extract_cuis,
    "invoice_number": extract_invoice_numbers,
    "money": extract_money_amounts,
}

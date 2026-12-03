import re


PATTERNS = {
    "email": re.compile(
        r"(?<![\w.+-])[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@"
        r"(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,63}\b",
        re.IGNORECASE,
    ),
    "phone": re.compile(
        r"(?<!\w)(?:\+?40|0)\s*(?:7\d{2}|[23]\d{1,2})"
        r"(?:[\s().-]?\d{2,3}){2,3}(?!\w)"
    ),
    "date": re.compile(
        r"\b(?:"
        r"(?:0?[1-9]|[12]\d|3[01])[-./](?:0?[1-9]|1[0-2])[-./](?:\d{2}|\d{4})"
        r"|(?:19|20)\d{2}[-./](?:0?[1-9]|1[0-2])[-./](?:0?[1-9]|[12]\d|3[01])"
        r"|(?:0?[1-9]|[12]\d|3[01])\s+"
        r"(?:ianuarie|februarie|martie|aprilie|mai|iunie|iulie|august|"
        r"septembrie|octombrie|noiembrie|decembrie|january|february|march|"
        r"april|may|june|july|august|september|october|november|december)"
        r"\s+(?:19|20)\d{2}"
        r")\b",
        re.IGNORECASE,
    ),
    "url": re.compile(r"\bhttps?://[^\s<>\"']+", re.IGNORECASE),
    "numeric_id": re.compile(
        r"\b(?:CNP|ID(?:\s*(?:number|no\.?))?|cod\s+numeric|"
        r"identification\s+(?:number|code))\s*[:#-]?\s*\d{6,20}\b",
        re.IGNORECASE,
    ),
    "cui": re.compile(
        r"\b(?:"
        r"(?:CUI|CIF|VAT(?:\s*(?:ID|No\.?))?)\s*[:#-]?\s*(?:RO\s*)?\d{2,10}"
        r"|RO\s*\d{2,10}"
        r")\b",
        re.IGNORECASE,
    ),
    "invoice_number": re.compile(
        r"\b(?:factura|invoice)\s*(?:nr\.?|num(?:ar|ber)?|#)?"
        r"\s*[:#-]?\s*[A-Z0-9][A-Z0-9./-]{1,30}\b",
        re.IGNORECASE,
    ),
    "money": re.compile(
        r"(?<!\w)(?:"
        r"(?:RON|LEI|EUR|USD|GBP|CAD|AUD|CHF|JPY|€|\$|£)\s*"
        r"\d{1,3}(?:[ .,'\u00a0]\d{3})*(?:[,.]\d{1,2})?"
        r"|"
        r"\d{1,3}(?:[ .,'\u00a0]\d{3})*(?:[,.]\d{1,2})?\s*"
        r"(?:RON|LEI|EUR|USD|GBP|CAD|AUD|CHF|JPY|€|\$|£)"
        r")(?!\w)",
        re.IGNORECASE,
    ),
}

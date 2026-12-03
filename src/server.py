import json
import os
from typing import Any

from google import genai
from mcp.server.fastmcp import FastMCP

from tools.document_tools import (
    CATEGORY_EXTRACTORS,
    extract_cuis as extract_cuis_from_text,
    extract_dates as extract_dates_from_text,
    extract_emails as extract_emails_from_text,
    extract_invoice_numbers as extract_invoice_numbers_from_text,
    extract_money_amounts as extract_money_amounts_from_text,
    extract_numeric_ids as extract_numeric_ids_from_text,
    extract_phone_numbers as extract_phone_numbers_from_text,
    extract_urls as extract_urls_from_text,
    find_sentences as find_sentences_in_text,
)


def _interpret_question(question: str) -> dict[str, str]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is required for query_document; "
            "set it in .env or use a specific extraction tool."
        )

    client = genai.Client(api_key=api_key)
    categories = ", ".join(CATEGORY_EXTRACTORS)
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite",
        contents=(
            "Classify the user's document question. Do not answer it. "
            "Return only JSON with keys action, category, keyword. "
            "action must be extract, count, or sentences. "
            f"category must be one of {categories}; for sentences it is ignored. "
            "Use sentences when the user asks where/in which sentences a "
            "word or phrase occurs; put that exact word or phrase in keyword. "
            "Use count for a number/count request; otherwise use extract. "
            f"Question: {question}"
        ),
        config={
            "response_mime_type": "application/json",
            "response_schema": {
                "type": "OBJECT",
                "properties": {
                    "action": {
                        "type": "STRING",
                        "enum": ["extract", "count", "sentences"],
                    },
                    "category": {
                        "type": "STRING",
                        "enum": list(CATEGORY_EXTRACTORS),
                    },
                    "keyword": {"type": "STRING"},
                },
                "required": ["action", "category", "keyword"],
            },
        },
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty interpretation.")

    try:
        intent: Any = json.loads(response.text)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Gemini returned an invalid question interpretation.") from exc

    if not isinstance(intent, dict):
        raise RuntimeError("Gemini returned an invalid question interpretation.")
    action = intent.get("action")
    category = intent.get("category")
    keyword = intent.get("keyword")
    if not isinstance(action, str) or action not in {"extract", "count", "sentences"}:
        raise RuntimeError(f"Unsupported question action: {action!r}")
    if action == "sentences":
        if not isinstance(keyword, str) or not keyword.strip():
            raise RuntimeError("Gemini did not identify a word or phrase to search for.")
        return {"action": action, "category": "", "keyword": keyword.strip()}
    if not isinstance(category, str) or category not in CATEGORY_EXTRACTORS:
        raise RuntimeError(f"Unsupported extraction category: {category!r}")
    return {"action": action, "category": category, "keyword": ""}


def answer_question(question: str, document_text: str) -> dict[str, Any]:
    intent = _interpret_question(question)
    if intent["action"] == "sentences":
        sentences = find_sentences_in_text(document_text, intent["keyword"])
        return {
            "keyword": intent["keyword"],
            "count": len(sentences),
            "sentences": sentences,
        }

    category = intent["category"]
    matches = CATEGORY_EXTRACTORS[category](document_text)
    if intent["action"] == "count":
        return {"category": category, "count": len(matches)}
    return {"category": category, "count": len(matches), "items": matches}


def create_server(document_name: str, document_text: str) -> FastMCP:
    server = FastMCP("Document Intelligence")

    @server.resource("document://current")
    def get_document() -> str:
        """Return the text extracted from the document opened by this server."""
        return document_text

    @server.tool()
    def extract_emails() -> list[str]:
        """Extract all email addresses from the loaded document."""
        return extract_emails_from_text(document_text)

    @server.tool()
    def extract_phone_numbers() -> list[str]:
        """Extract phone numbers from the loaded document."""
        return extract_phone_numbers_from_text(document_text)

    @server.tool()
    def extract_dates() -> list[str]:
        """Extract calendar dates from the loaded document."""
        return extract_dates_from_text(document_text)

    @server.tool()
    def extract_urls() -> list[str]:
        """Extract web addresses from the loaded document."""
        return extract_urls_from_text(document_text)

    @server.tool()
    def extract_numeric_ids() -> list[str]:
        """Extract labeled numeric identification codes from the document."""
        return extract_numeric_ids_from_text(document_text)

    @server.tool()
    def extract_cuis() -> list[str]:
        """Extract Romanian CUI/CIF and VAT identification numbers."""
        return extract_cuis_from_text(document_text)

    @server.tool()
    def extract_invoice_numbers() -> list[str]:
        """Extract invoice numbers from the loaded document."""
        return extract_invoice_numbers_from_text(document_text)

    @server.tool()
    def extract_money_amounts() -> list[str]:
        """Extract monetary amounts and their currencies."""
        return extract_money_amounts_from_text(document_text)

    @server.tool()
    def find_sentences(keyword: str) -> list[str]:
        """Return sentences containing the specified word or phrase."""
        return find_sentences_in_text(document_text, keyword)

    @server.tool()
    def query_document(question: str) -> dict[str, Any]:
        """Interpret a natural-language request and query the loaded document."""
        return answer_question(question, document_text)

    @server.tool()
    def get_document_info() -> dict[str, str | int]:
        """Return the loaded document name and character count."""
        return {"name": document_name, "characters": len(document_text)}

    return server

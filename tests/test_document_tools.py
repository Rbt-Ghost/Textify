import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from src.document_loader import load_document
from src.server import _interpret_question, answer_question
from tools.document_tools import (
    extract_cuis,
    extract_dates,
    extract_emails,
    extract_invoice_numbers,
    extract_money_amounts,
    extract_numeric_ids,
    extract_phone_numbers,
    extract_urls,
    find_sentences,
)


class DocumentToolsTests(unittest.TestCase):
    def test_extracts_supported_document_values(self) -> None:
        text = (
            "Email Ana.Example@example.com; phone +40 721 234 567. "
            "Date 03.12.2026, url https://example.com/page. "
            "CNP: 1960523123456, CUI RO12345678, factura nr. AB-123. "
            "Total 1.250,50 RON."
        )

        self.assertEqual(extract_emails(text), ["Ana.Example@example.com"])
        self.assertEqual(extract_phone_numbers(text), ["+40 721 234 567"])
        self.assertEqual(extract_dates(text), ["03.12.2026"])
        self.assertEqual(extract_urls(text), ["https://example.com/page"])
        self.assertEqual(extract_numeric_ids(text), ["CNP: 1960523123456"])
        self.assertEqual(extract_cuis(text), ["CUI RO12345678"])
        self.assertEqual(extract_invoice_numbers(text), ["factura nr. AB-123"])
        self.assertEqual(extract_money_amounts(text), ["1.250,50 RON"])

    def test_find_sentences_matches_case_insensitively_as_a_phrase(self) -> None:
        text = "Banana bread is ready. A banana is ripe! Bananas are different."

        self.assertEqual(
            find_sentences(text, "banana"),
            ["Banana bread is ready.", "A banana is ripe!"],
        )

    def test_empty_sentence_search_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            find_sentences("Some text.", " ")

    def test_loads_utf8_text_and_rejects_unsupported_extensions(self) -> None:
        with TemporaryDirectory() as directory:
            text_file = Path(directory) / "document.md"
            text_file.write_text("Salut!", encoding="utf-8")
            self.assertEqual(load_document(text_file), "Salut!")

            unsupported_file = Path(directory) / "document.csv"
            unsupported_file.write_text("value", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unsupported file type"):
                load_document(unsupported_file)

    @patch("src.server._interpret_question")
    def test_natural_language_question_returns_matching_sentences(
        self, interpret_question: Mock
    ) -> None:
        interpret_question.return_value = {
            "action": "sentences",
            "category": "",
            "keyword": "banana",
        }

        answer = answer_question(
            "in which sentences does banana appear?",
            "Banana bread is ready. This sentence is unrelated.",
        )

        self.assertEqual(answer["count"], 1)
        self.assertEqual(answer["sentences"], ["Banana bread is ready."])

    def test_gemini_schema_uses_only_nonempty_category_values(self) -> None:
        with (
            patch.dict(
                "os.environ", {"GEMINI_API_KEY": "test-key"}, clear=True
            ),
            patch("src.server.genai.Client") as gemini_client,
        ):
            gemini_client.return_value.models.generate_content.return_value.text = (
                '{"action":"extract","category":"email","keyword":""}'
            )

            intent = _interpret_question("care sunt adresele de email?")

        schema = gemini_client.return_value.models.generate_content.call_args.kwargs[
            "config"
        ]["response_schema"]
        category_enum = schema["properties"]["category"]["enum"]
        self.assertTrue(category_enum)
        self.assertNotIn("", category_enum)
        self.assertEqual(intent["category"], "email")
        self.assertEqual(
            gemini_client.return_value.models.generate_content.call_args.kwargs[
                "model"
            ],
            "gemini-3.5-flash-lite",
        )


if __name__ == "__main__":
    unittest.main()

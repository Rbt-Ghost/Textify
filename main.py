import argparse
import json
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.genai.errors import APIError

from src.document_loader import load_document
from src.server import answer_question, create_server


def resolve_mode(mode: str, stdin_is_tty: bool) -> str:
    if mode == "auto":
        return "interactive" if stdin_is_tty else "mcp"
    return mode


def run_interactive(document_name: str, document_text: str) -> None:
    print(
        f"Loaded {document_name} ({len(document_text)} characters). "
        "Ask a question, or type /quit to exit."
    )
    while True:
        try:
            question = input("document> ").strip()
        except EOFError:
            print()
            return

        if question.lower() in {"/quit", "/exit", "quit", "exit"}:
            return
        if not question:
            continue

        try:
            answer = answer_question(question, document_text)
        except (APIError, RuntimeError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            continue
        print(json.dumps(answer, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Document intelligence MCP server and interactive CLI."
    )
    parser.add_argument(
        "document",
        type=Path,
        help="Path to a .md, .txt, .pdf, or .docx document",
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "interactive", "mcp"),
        default="auto",
        help=(
            "auto selects the terminal prompt for a TTY, otherwise MCP stdio "
            "(default)"
        ),
    )
    args = parser.parse_args()

    logging.basicConfig(stream=sys.stderr, level=logging.INFO)
    load_dotenv()

    try:
        document_text = load_document(args.document)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    mode = resolve_mode(args.mode, sys.stdin.isatty())
    if mode == "interactive":
        run_interactive(args.document.name, document_text)
        return

    server = create_server(args.document.name, document_text)
    server.run(transport="stdio")


if __name__ == "__main__":
    main()

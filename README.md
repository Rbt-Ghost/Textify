# Document Intelligence MCP

An MCP server that loads one local document and exposes regex-based extraction
tools for email addresses, phone numbers, dates, URLs, numeric IDs, Romanian
CUI/CIF values, invoice numbers, and money amounts. It also searches for a word
or phrase in document sentences.

Supported input formats: `.md`, `.txt`, `.pdf`, and `.docx`. PDF extraction
reads embedded text; scanned PDFs without a text layer are not OCR-processed.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in `.env` to enable the natural-language `query_document`
tool. `GEMINI_MODEL` optionally overrides the default `gemini-3.5-flash-lite`
model. Gemini receives only the question to classify, not the document
contents. The individual extraction and sentence-search tools work without an
API key.

## Run

In PowerShell, run with the path to one document. When attached to a terminal,
the program automatically opens an interactive prompt. Type a question and use
`/quit` to exit:

```powershell
python main.py resources\sample_contact.txt
```

Natural-language questions use Gemini to identify the requested extraction;
set `GEMINI_API_KEY` in `.env` first. The same command started by an MCP client
uses MCP `stdio` automatically because the client provides piped input. You can
force either behavior with `--mode interactive` or `--mode mcp`. Do not type
questions into a process running in MCP mode or redirect its standard output:
that stream carries MCP messages.

For example, add a server entry to the MCP client's configuration (replace the
paths with the absolute paths on your machine):

```json
{
  "servers": {
    "document-intelligence": {
      "type": "stdio",
      "command": "C:\\Users\\you\\Textify\\.venv\\Scripts\\python.exe",
      "args": [
        "C:\\Users\\you\\Textify\\main.py",
        "C:\\Users\\you\\Textify\\resources\\document.pdf"
      ]
    }
  }
}
```

The server offers dedicated tools such as `extract_emails`,
`extract_phone_numbers`, `extract_dates`, `extract_cuis`,
`extract_invoice_numbers`, `extract_money_amounts`, and `find_sentences`.
Use `query_document` for natural-language requests such as “câte adrese de
email sunt?” or “în ce propoziții apare cuvântul banana?”.

## Tests

```powershell
python -m unittest discover -s tests
```
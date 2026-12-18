# Reliable n8n + AI automation demos

Three production-style n8n workflows. Each one is built to **fail loudly, not silently**:
retries on every external call, input validation, tolerant parsing of AI output, and an Error Trigger that sends a Telegram alert with the failing node and a link to the execution.

| Demo | What it does | Nodes |
|---|---|---|
| 1 · AI lead qualifier | Web form/webhook → validates input → Claude scores the lead 1-10 → logs to Google Sheets → instant Telegram alert for hot leads | Webhook, IF, HTTP Request (Claude API), Code, Google Sheets, Telegram, Error Trigger |
| 2 · AI inbox assistant | New Gmail message → Claude classifies (sales / support / invoice / spam) and writes a reply → saved as a **draft**, never sent automatically → logged to Sheets | Gmail Trigger, HTTP Request, Code, IF, Gmail, Google Sheets, Error Trigger |
| 3 · Scheduled scraper | Every morning → fetch page → CSS extraction → clean prices → upsert into Google Sheets (no duplicates). If 0 items come back (layout changed) it throws and alerts | Schedule, HTTP Request, HTML, Code, Google Sheets, Error Trigger |

![Demo 1](img/1-ai-lead-qualifier.png)
![Demo 2](img/2-ai-inbox-assistant.png)
![Demo 3](img/3-scheduled-scraper.png)

## Tested, not just drawn
`test/run.sh` builds offline copies of each workflow (credentialed nodes replaced by realistic mocks) and runs them in a real n8n instance:

```
PASS demo1: invalid lead goes to 'Log invalid input'
PASS demo1: 2 valid leads scored and logged
PASS demo1: only the hot lead triggers Telegram
PASS demo2: broken AI JSON falls back to 'other' without crashing
PASS demo2: spam is skipped, 2 drafts saved
PASS demo3: 2 books extracted with numeric prices
PASS demo3: empty page fails loudly instead of writing empty rows
```
(n8n 2.x, Node 24, 18 Dec 2026.) Requirements: `n8n` on PATH, Python 3. Diagrams: `python3 test/diagram.py .`

## Run them
1. n8n → *Import from file* → pick the JSON.
2. Create credentials: Google Sheets, Gmail, Telegram, and a Header Auth credential named `x-api-key` with your Anthropic key.
3. Set environment variables listed in each workflow's sticky note.
4. Workflow settings → *Error workflow* → select the same workflow (enables the alert branch).

Demo 3 targets books.toscrape.com, a site built for scraping practice. For client work, scrape only public data from sites whose terms allow it.

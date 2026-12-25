# Contributing

Thanks for helping improve Rajnish Instagram Agent MCP.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -q
```

## Rules
- Never commit API keys, tokens or a real `.env` file.
- Keep the safety boundaries: no Instagram login, scraping, auto-posting
  or unsolicited DMs.
- Add a test for every fix or new tool.
- Hindi and Hinglish text must keep working — test with Devanagari input.

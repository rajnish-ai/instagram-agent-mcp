# Rajnish Instagram Agent MCP

A production-oriented MCP server that exposes 13 Instagram content workflows plus deterministic local analysis tools. It is based on the workflow concepts of `Jakeschincariol/instagram-agent-skill`, but this is an independent implementation and does not bundle or claim to be the original author's code.

**Owner:** Rajnish Kumar  
**Version:** 1.0.0  
**Transport:** MCP over stdio  
**Runtime:** Python 3.10+  
**License:** MIT

## What it does

### AI-assisted workflows (13)
- Reels: hooks, script, on-screen text, visual direction and beat sheet
- Viral research worksheet (manual research; no scraping)
- Caption drafting and search-term integration
- Carousel structure and slide copy
- Story sequence
- Profile audit
- Seven-day content plan
- Comment drafting
- Comment classification and reply drafting
- Consent-based DM flow design
- Repurposing long-form source material
- Post-performance audit
- Editorial voice cleanup

### Deterministic local tools
- Five-signal hook scoring heuristic
- Script-to-beat-sheet timing
- Caption linter and 125-character preview
- Typography/filler cleanup
- Editorial writing-quality heuristics
- TSV swipe-file/outlier analysis
- 12-part profile rubric and score validation

The deterministic tools work without an API key. AI workflows either call an OpenAI-compatible endpoint configured by you, or return a complete prompt for the MCP host model to execute.

## Safety boundaries

This server deliberately does **not**:
- ask for Instagram passwords, session cookies or recovery codes;
- scrape Instagram or automate browser actions;
- auto-follow, like, comment, send unsolicited DMs or publish posts;
- claim that text heuristics predict virality or reliably detect AI authorship.

Publishing should remain a human-approved step. If you later add Meta's official publishing API, implement it as a separate opt-in integration with OAuth, least-privilege scopes, token encryption, audit logs and Meta app review.

## Quick start

### 1. Install Python

Use Python 3.10 or newer.

### 2. Download and install

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -e .
```

### 3. Configure an AI provider (optional)

Copy `.env.example` to `.env` and set:

```env
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=your_provider_key
LLM_MODEL=gpt-4o-mini
LLM_TIMEOUT_SECONDS=45
```

The server reads environment variables. For local development, load `.env` in your shell or use a process manager that injects environment variables. `.env` is gitignored. Do not commit API keys.

For OpenRouter, set `LLM_BASE_URL=https://openrouter.ai/api/v1` and choose a model available to your account. Other OpenAI-compatible providers can be used if they implement `/chat/completions`.

### 4. Run

```bash
instagram-agent-mcp
```

MCP uses stdio. Do not run it in a terminal and type arbitrary text into stdin; launch it from an MCP client.

## MCP client configuration

Example for an MCP client that supports local stdio servers:

```json
{
  "mcpServers": {
    "rajnish-instagram-agent": {
      "command": "python",
      "args": ["-m", "instagram_agent_mcp.server"],
      "env": {
        "LLM_BASE_URL": "https://api.openai.com/v1",
        "LLM_API_KEY": "REPLACE_WITH_YOUR_KEY",
        "LLM_MODEL": "gpt-4o-mini"
      }
    }
  }
}
```

If installed in a virtual environment, use the absolute path to `.venv/bin/python` (Windows: `.venv\\Scripts\\python.exe`) or the absolute path to the installed `instagram-agent-mcp` executable. Never paste a real API key into a public config file or repository.

## Tool catalogue

| Tool | Purpose |
|---|---|
| `instagram_agent_status` | Health and provider status |
| `instagram_skill_catalog` | List workflows |
| `instagram_generate` | Generic 13-skill dispatcher |
| `instagram_score_hook` | Score a hook |
| `instagram_build_beat_sheet` | Time a script |
| `instagram_lint_caption` | Lint caption |
| `instagram_humanize_text` | Editorial cleanup |
| `instagram_score_writing` | Local editorial heuristics |
| `instagram_analyse_swipe_file` | Analyse manually collected TSV |
| `instagram_profile_rubric` | Return profile rubric |
| `instagram_score_profile` | Validate profile score JSON |
| `instagram_create_content_plan` | Seven-day plan |
| `instagram_create_reel` | Reel package |
| `instagram_create_carousel` | Carousel package |
| `instagram_create_story_sequence` | Story sequence |
| `instagram_create_caption` | Caption |
| `instagram_repurpose_source` | Repurpose source material |
| `instagram_prepare_viral_research` | Manual research worksheet |
| `instagram_draft_dm_flow` | Opt-in DM flow |
| `instagram_draft_comment_replies` | Classify/reply to comments |
| `instagram_audit_profile` | Profile audit |
| `instagram_audit_posts` | Metrics audit |
| `instagram_edit_for_voice` | Voice-aware edit |

## Test

```bash
pip install -e ".[dev]"
pytest -q
```

## Docker

```bash
docker build -t rajnish-instagram-agent-mcp .
docker run --rm -i \
  -e LLM_BASE_URL=https://api.openai.com/v1 \
  -e LLM_API_KEY="$LLM_API_KEY" \
  -e LLM_MODEL=gpt-4o-mini \
  rajnish-instagram-agent-mcp
```

MCP stdio requires an interactive stdin/stdout connection. Use Docker from an MCP client configuration rather than starting a detached container.

## Deployment notes

For a hosted remote MCP endpoint, stdio is not enough. Add an authenticated Streamable HTTP transport behind HTTPS, OAuth or service authentication, request limits, per-user quotas, structured audit logging, secret management and tenant isolation. Do not expose an unauthenticated MCP endpoint to the public internet.

## Original project and attribution

Workflow inspiration and compatibility target:
https://github.com/Jakeschincariol/instagram-agent-skill

The original project describes itself as MIT licensed. Review and retain the original repository's `LICENSE` when copying any of its source files. This implementation contains newly written server and helper code; it does not include the original Python helper source files or skill markdown.

## Commercial readiness checklist

- [x] MCP stdio server
- [x] 13 content workflows
- [x] Local analysis utilities
- [x] Optional OpenAI-compatible provider
- [x] No secrets hardcoded
- [x] Input validation on bounded fields
- [x] Safe human-in-the-loop publishing boundary
- [x] Unit tests for core helpers
- [ ] Add your provider credentials locally
- [ ] Run tests in your target environment
- [ ] Add OAuth and authenticated Streamable HTTP before multi-user hosting
- [ ] Complete Meta app review before any official publishing integration

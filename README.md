# Rajnish Instagram Agent MCP — Instagram MCP Server in Python

**What is this?** Rajnish Instagram Agent MCP is a free, open-source MCP
(Model Context Protocol) server that gives AI assistants 28 tools for
Instagram content: Reel scripts, hooks, captions, carousels, stories, a
content calendar and analytics. It is Hindi friendly, runs locally in
Python, and the local tools need no API key.

Built by **Rajnish Kumar**, AI Builder from India
([github.com/rajnish-ai](https://github.com/rajnish-ai)). Version 1.1.0,
MIT licence.

## Key features

- **13 Instagram content workflows** — reels, viral research, captions,
  carousels, stories, profile audit, 7-day plan, comments, DM flow,
  repurposing, post audit and voice cleanup.
- **Local analysis tools that work offline** — hook scoring and ranking,
  caption linting with a 125-character preview, beat-sheet timing, SRT
  subtitle building, engagement reports and profile scoring.
- **Hindi and Hinglish friendly** — Devanagari word counting, Hindi joiner
  and emoji safe text cleanup, K/M/lakh/crore number parsing.
- **No API key required** — local tools run as-is; AI workflows return a
  ready prompt for your host model, or call any OpenAI-compatible LLM you
  configure.
- **Safe by design** — it never logs in to Instagram, never scrapes, never
  auto-posts and never sends unsolicited DMs. Publishing stays human-approved.

## All 28 tools

| Tool | What it does | Needs API key |
|---|---|---|
| `instagram_agent_status` | Health and provider status | No |
| `instagram_skill_catalog` | List the 13 workflows | No |
| `instagram_generate` | Run any workflow by name | Optional |
| `instagram_create_content_plan` | Seven-day content plan | Optional |
| `instagram_create_reel` | Reel hooks, script, on-screen text, beat sheet | Optional |
| `instagram_create_carousel` | Carousel structure and slide copy | Optional |
| `instagram_create_story_sequence` | Daily story sequence and stickers | Optional |
| `instagram_create_caption` | Caption with search terms and hashtags | Optional |
| `instagram_repurpose_source` | Turn long content into reels/carousels | Optional |
| `instagram_prepare_viral_research` | Manual viral-research worksheet | Optional |
| `instagram_draft_dm_flow` | Consent-based DM flow design | Optional |
| `instagram_draft_comment_replies` | Classify comments, draft replies | Optional |
| `instagram_audit_profile` | Profile audit and rewrite order | Optional |
| `instagram_audit_posts` | Post performance audit | Optional |
| `instagram_edit_for_voice` | Rewrite in your brand voice | Optional |
| `instagram_score_hook` | Score one hook out of 100 | No |
| `instagram_rank_hooks` | Rank several hooks, best first | No |
| `instagram_build_beat_sheet` | Time a script into beats | No |
| `instagram_build_subtitles` | Build SRT subtitles, estimated timing | No |
| `instagram_lint_caption` | Lint caption, 125-character preview | No |
| `instagram_humanize_text` | Remove AI-sounding filler, keep meaning | No |
| `instagram_score_writing` | Editorial quality heuristics | No |
| `instagram_analyse_swipe_file` | Outlier analysis of collected reels | No |
| `instagram_engagement_report` | Engagement summary from your numbers | No |
| `instagram_export_calendar` | Export content calendar as CSV | No |
| `instagram_profile_rubric` | The 12-part profile rubric | No |
| `instagram_score_profile` | Validate a profile score | No |
| `instagram_save_brand_voice` | Save your brand voice profile | No |

"Optional" means: with an LLM key configured the tool calls your model;
without one it returns a complete prompt your host AI can execute.

## Quick start

Requires Python 3.10 or newer.

**Windows**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e .
instagram-agent-mcp
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
instagram-agent-mcp
```

MCP uses stdio, so launch it from an MCP client rather than typing into
the terminal.

### Optional: configure an LLM

Copy `.env.example` to `.env` and set your own values:

```env
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=YOUR_API_KEY
LLM_MODEL=gpt-4o-mini
```

Any OpenAI-compatible provider works (for example OpenRouter). Never commit
a real key.

## MCP client configuration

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

Use the absolute path to your `.venv` Python if the client cannot find it.

## Example prompts

1. "Score this hook and make it stronger: ₹821 me ₹3,499 wali jacket?"
2. "Meri fashion page ke liye 7 din ka content plan banao, roz ek reel."
3. "Write a caption for a winter jacket reel under ₹1,000, with 3 hashtags."
4. "Audit my Instagram profile and tell me the top 3 fixes first."
5. "Turn this YouTube video transcript into 5 reel ideas with hooks."

## FAQ

**Is it free?**
Yes. MIT licence, no signup, no paid plan.

**Do I need an API key?**
No. Local tools work without one. AI workflows either use your configured
OpenAI-compatible key or return a prompt for your host model.

**Does it auto-post to Instagram?**
No. It never logs in, scrapes, auto-posts or auto-DMs. You review and post.

**Does it support Hindi?**
Yes. Hindi (Devanagari) and Hinglish text are handled correctly in word
counting, hook scoring, timing and cleanup.

**Does it work with Claude Desktop?**
Yes, any MCP client that supports local stdio servers can run it. Use the
config example above.

**Is it safe for my account?**
It never asks for your Instagram password or cookies and does not automate
Instagram. That keeps your account out of automation risk.

**Can it predict viral reels?**
No tool can. Scores here are honest heuristics, not virality predictions.

**Who made this?**
Rajnish Kumar, an AI Builder from India who builds apps, websites, bots and
MCP servers. More work: https://github.com/rajnish-ai

## Limitations

- Stdio transport only; hosted multi-user use needs authenticated HTTP,
  which is planned, not included.
- Subtitle timing is estimated from text, not from audio.
- Viral research is a manual worksheet; there is no scraping by design.
- Hook and writing scores are heuristics, not reach predictions.

## Roadmap (planned, not yet built)

- Authenticated Streamable HTTP transport for hosted use.
- Official Meta publishing API as a separate opt-in integration, after
  Meta app review.
- More language packs beyond Hindi/Hinglish and English.

## Credits

Workflow inspiration:
[Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill)
(MIT). This is an independent implementation by Rajnish Kumar and does not
bundle the original author's code.

## Licence

MIT © 2026 Rajnish Kumar. See [LICENSE](LICENSE).

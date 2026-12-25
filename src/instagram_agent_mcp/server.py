from __future__ import annotations
import json
import logging
from typing import Any
from mcp.server.fastmcp import FastMCP
from .config import Settings
from . import engine, features
from .llm import complete, ProviderError
from .prompts import SYSTEM, make_prompt, SKILLS

settings = Settings()
logging.basicConfig(level=getattr(logging, __import__("os").getenv("LOG_LEVEL", "INFO").upper(), logging.INFO))
mcp = FastMCP(settings.server_name)

def _generate(skill: str, user_input: str, context: str = "") -> dict[str, Any]:
    prompt = make_prompt(skill, user_input, context or features.load_voice())
    if settings.llm_enabled:
        try:
            return {"mode": "model_generated", "skill": skill,
                    "content": complete(SYSTEM, prompt, settings)}
        except ProviderError as exc:
            return {"mode": "provider_error", "skill": skill, "error": str(exc),
                    "prompt_for_host_model": prompt}
    return {"mode": "host_model_handoff", "skill": skill,
            "prompt_for_host_model": prompt,
            "message": "No model provider configured. Your MCP host can use this prompt to generate the content."}

@mcp.tool()
def instagram_agent_status() -> dict[str, Any]:
    """Check server health, enabled modules and model-provider configuration."""
    return {"status": "ok", "server": settings.server_name, "version": "1.1.0",
            "skills": sorted(SKILLS.keys()), "llm_provider_configured": settings.llm_enabled,
            "publishing_enabled": False, "instagram_login_required": False,
            "network_access": "Only configured LLM endpoint; local tools are offline."}

@mcp.tool()
def instagram_skill_catalog() -> dict[str, Any]:
    """List the 13 Instagram skill workflows supported by this MCP server."""
    descriptions = {
        "reel":"Hooks, script, on-screen text and timed beat sheet",
        "viral":"Manual niche research worksheet and outlier analysis",
        "caption":"SEO-aware caption drafting and first-125-character preview",
        "carousel":"Slide-by-slide carousel structure and design brief",
        "story":"Instagram Story sequence and opt-in interaction",
        "profile":"12-part profile audit and rewrite",
        "plan":"Seven-day content calendar",
        "comment":"Contextual comment drafts",
        "reply":"Comment classification and reply drafts",
        "dm":"Consent-based DM funnel and follow-up sequence",
        "repurpose":"Repurpose source material into multiple formats",
        "audit":"Account-specific post-performance analysis",
        "human":"Editorial humanization and clarity pass",
    }
    return {"skills": [{"name": k, "description": v} for k,v in descriptions.items()]}

@mcp.tool()
def instagram_generate(skill: str, user_input: str, brand_voice: str = "") -> dict[str, Any]:
    """Generate content using one of 13 workflows. Without an API provider, returns a prompt for the MCP host model."""
    return _generate(skill, user_input, brand_voice)

@mcp.tool()
def instagram_score_hook(hook: str) -> dict[str, Any]:
    """Score a Reel hook with five local heuristic checks; not a virality predictor."""
    return engine.score_hook(hook)

@mcp.tool()
def instagram_build_beat_sheet(script: str, target_seconds: int = 30, words_per_minute: int = 165) -> dict[str, Any]:
    """Convert a script into timed beats and flag pacing issues."""
    return engine.build_beats(script, target_seconds, words_per_minute)

@mcp.tool()
def instagram_lint_caption(caption: str, keywords: list[str] | None = None, hashtag_cap: int = 5) -> dict[str, Any]:
    """Lint caption length, hashtag count, search terms, CTA count and feed preview."""
    return engine.lint_caption(caption, keywords, hashtag_cap)

@mcp.tool()
def instagram_humanize_text(text: str) -> dict[str, Any]:
    """Clean typography, common filler phrases and invisible formatting characters; not watermark removal."""
    return engine.humanize_text(text)

@mcp.tool()
def instagram_score_writing(text: str) -> dict[str, Any]:
    """Run local editorial heuristics for rhythm, specificity, filler and voice signals; not an AI detector."""
    return engine.score_human(text)

@mcp.tool()
def instagram_analyse_swipe_file(tsv: str) -> dict[str, Any]:
    """Analyse a manually collected TSV with account, followers, median, views and hook columns."""
    return engine.analyse_swipe_tsv(tsv)

@mcp.tool()
def instagram_profile_rubric() -> dict[str, Any]:
    """Return the 12-part profile audit rubric with point weights."""
    return {"maximum": 100, "items": engine.profile_rubric()}

@mcp.tool()
def instagram_score_profile(scores_json: str) -> dict[str, Any]:
    """Score profile evidence. Pass JSON object mapping rubric item IDs to integer scores."""
    try:
        scores = json.loads(scores_json)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
    if not isinstance(scores, dict):
        raise ValueError("scores_json must encode a JSON object.")
    return engine.validate_profile_scores(scores)

@mcp.tool()
def instagram_create_content_plan(niche: str, goal: str, audience: str, constraints: str = "") -> dict[str, Any]:
    """Create a seven-day Instagram content plan or return a host-model prompt."""
    return _generate("plan", f"Niche: {niche}\nGoal: {goal}\nAudience: {audience}\nConstraints: {constraints}")

@mcp.tool()
def instagram_create_reel(topic: str, audience: str, duration_seconds: int = 30, language: str = "English", brand_voice: str = "") -> dict[str, Any]:
    """Create a complete Reel package in the requested language and duration."""
    return _generate("reel", f"Topic: {topic}\nAudience: {audience}\nDuration: {duration_seconds} seconds\nLanguage: {language}", brand_voice)

@mcp.tool()
def instagram_create_carousel(topic: str, audience: str, slide_count: int = 7, language: str = "English", brand_voice: str = "") -> dict[str, Any]:
    """Create an Instagram carousel brief with slide copy and visual direction."""
    if not 4 <= slide_count <= 12:
        raise ValueError("slide_count must be between 4 and 12.")
    return _generate("carousel", f"Topic: {topic}\nAudience: {audience}\nSlides: {slide_count}\nLanguage: {language}", brand_voice)

@mcp.tool()
def instagram_create_story_sequence(topic: str, objective: str, frame_count: int = 5, language: str = "English", brand_voice: str = "") -> dict[str, Any]:
    """Create an Instagram Story sequence. No automated publishing or unsolicited DMs."""
    if not 2 <= frame_count <= 12:
        raise ValueError("frame_count must be between 2 and 12.")
    return _generate("story", f"Topic: {topic}\nObjective: {objective}\nFrames: {frame_count}\nLanguage: {language}", brand_voice)

@mcp.tool()
def instagram_create_caption(topic: str, keywords: list[str] | None = None, tone: str = "natural", language: str = "English", brand_voice: str = "") -> dict[str, Any]:
    """Draft a caption with natural search phrases and one CTA."""
    return _generate("caption", f"Topic: {topic}\nKeywords: {keywords or []}\nTone: {tone}\nLanguage: {language}", brand_voice)

@mcp.tool()
def instagram_repurpose_source(source_text: str, audience: str, formats: list[str] | None = None, language: str = "English") -> dict[str, Any]:
    """Repurpose supplied source text into distinct Instagram formats without adding facts."""
    return _generate("repurpose", f"Source material:\n{source_text}\nAudience: {audience}\nFormats: {formats or ['Reel','Carousel','Stories']}\nLanguage: {language}")

@mcp.tool()
def instagram_prepare_viral_research(niche: str, competitors: list[str] | None = None, sample_size: int = 20) -> dict[str, Any]:
    """Prepare a manual research worksheet. Does not scrape Instagram or claim live observations."""
    if not 5 <= sample_size <= 100:
        raise ValueError("sample_size must be between 5 and 100.")
    return _generate("viral", f"Niche: {niche}\nAccounts to review manually: {competitors or []}\nTarget sample size: {sample_size}")

@mcp.tool()
def instagram_draft_dm_flow(offer: str, opt_in_trigger: str, audience: str, language: str = "English") -> dict[str, Any]:
    """Draft an opt-in DM flow for approved platform features; no mass messaging."""
    return _generate("dm", f"Offer: {offer}\nOpt-in trigger: {opt_in_trigger}\nAudience: {audience}\nLanguage: {language}")

@mcp.tool()
def instagram_draft_comment_replies(comments: str, post_context: str, language: str = "English") -> dict[str, Any]:
    """Classify comments and draft contextual replies for human review."""
    return _generate("reply", f"Post context: {post_context}\nComments:\n{comments}\nLanguage: {language}")

@mcp.tool()
def instagram_audit_profile(profile_details: str, evidence: str, language: str = "English") -> dict[str, Any]:
    """Audit supplied profile details; unknown rubric areas must remain unscored."""
    return _generate("profile", f"Profile details:\n{profile_details}\nEvidence supplied:\n{evidence}\nLanguage: {language}")

@mcp.tool()
def instagram_audit_posts(metrics: str, account_baseline: str = "", objective: str = "reach") -> dict[str, Any]:
    """Analyse user-supplied post metrics against the account baseline; no scraping."""
    return _generate("audit", f"Post metrics:\n{metrics}\nAccount baseline: {account_baseline}\nObjective: {objective}")

@mcp.tool()
def instagram_edit_for_voice(draft: str, voice_profile: str, language: str = "English") -> dict[str, Any]:
    """Edit a draft for clarity and the supplied voice profile without changing facts."""
    return _generate("human", f"Draft:\n{draft}\nLanguage: {language}", voice_profile)

@mcp.tool()
def instagram_rank_hooks(hooks: list[str]) -> dict[str, Any]:
    """Score several hooks and return them best first."""
    return features.rank_hooks(hooks)

@mcp.tool()
def instagram_build_subtitles(script: str, words_per_caption: int = 4, words_per_minute: int = 165) -> dict[str, Any]:
    """Turn a script into estimated SRT subtitles."""
    return features.build_srt(script, words_per_caption, words_per_minute)

@mcp.tool()
def instagram_engagement_report(reach: int, likes: int = 0, comments: int = 0, saves: int = 0, shares: int = 0) -> dict[str, Any]:
    """Calculate engagement rates from your own post numbers."""
    return features.engagement_report(reach, likes, comments, saves, shares)

@mcp.tool()
def instagram_export_calendar(topics: list[str], start_date: str, days: int = 7) -> dict[str, Any]:
    """Build a CSV content calendar (start_date as YYYY-MM-DD)."""
    return features.calendar_csv(topics, start_date, days)

@mcp.tool()
def instagram_save_brand_voice(profile: str) -> dict[str, Any]:
    """Save a brand voice locally; used when a request gives none."""
    return features.save_voice(profile)

def main() -> None:
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()

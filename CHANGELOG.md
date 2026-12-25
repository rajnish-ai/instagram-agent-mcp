# Changelog

## v1.1.0 — 2026-12-25

### Added
- 5 new tools (28 total): `instagram_rank_hooks`, `instagram_build_subtitles`
  (SRT with estimated timing), `instagram_engagement_report`,
  `instagram_export_calendar` (CSV), `instagram_save_brand_voice`.

### Fixed
- Line breaks no longer disappear in `humanize_text`.
- Hindi (Devanagari) word counting works, so hook scores and beat timing
  are correct for Hindi scripts.
- View counts like `1.2M`, `5K`, lakh and crore are parsed correctly.
- Emoji sequences and Hindi joiners are no longer broken by text cleanup.

## v1.0.0 — 2026-12-25

- First release: 23 tools, 13 Instagram content workflows, local analysis
  tools that work without an API key, optional OpenAI-compatible LLM.

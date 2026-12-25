from __future__ import annotations
import csv
import io
import re
import statistics
import unicodedata
from typing import Any

class _Words:
    """Unicode-aware tokenizer: keeps Hindi matras attached to their word."""
    def findall(self, text: str) -> list[str]:
        out = []
        for token in re.split(r"[\s,.!?;:।॥()\[\]{}\"“”…—–/|]+", text):
            token = token.strip("#@*_~<>+=")
            if any(unicodedata.category(c)[0] in "LN" for c in token):
                out.append(token)
        return out

WORD_RE = _Words()
INVISIBLE_CATEGORIES = {"Cf", "Cc", "Cs"}
INVISIBLE_EXPLICIT = {"\u00ad", "\u034f", "\u061c", "\u180e", "\u200b", "\u200c",
                      "\u200d", "\u2060", "\ufeff", "\u202a", "\u202b", "\u202c",
                      "\u202d", "\u202e", "\u2066", "\u2067", "\u2068", "\u2069"}

SLOP = {
    "delve": "explore", "leverage": "use", "unlock": "access",
    "game-changer": "useful change", "revolutionary": "new",
    "in today's digital age": "", "in today's fast-paced world": "",
    "it's important to note": "", "without further ado": "",
    "elevate": "improve", "seamless": "smooth", "robust": "reliable",
    "cutting-edge": "modern", "harness": "use", "tapestry": "mix",
}

HOOK_FORMULAS = [
    ("Cost confession", re.compile(r"\$\s?\d[\d,]*\s+(?:is|was) what|cost (?:me|us)|lost .{0,25}\$", re.I)),
    ("Negative command", re.compile(r"^\s*(?:stop|quit|never|don't|dont)\b|बंद करो|मत करो|band karo|mat karo", re.I)),
    ("Nobody tells you", re.compile(r"\b(?:nobody|no one) (?:ever )?(?:tells|told|says|said)\b", re.I)),
    ("The replacement", re.compile(r"\breplaced\b.*\$|\$.*\breplaced\b", re.I)),
    ("Time collapse", re.compile(r"\bused to take\b|\bnow (?:it )?takes?\b", re.I)),
    ("The receipt", re.compile(r"\bfor \d+ (?:days?|weeks?|months?)\b.*\bnumbers\b", re.I)),
    ("The steal", re.compile(r"^\s*steal (?:this|these|my)\b", re.I)),
    ("If this, then watch", re.compile(r"^\s*if (?:you|your|i|we)\b", re.I)),
    ("Numbered list", re.compile(r"^\s*\d+ \w+")),
    ("Before and after", re.compile(r"\bbefore\b.*\bafter\b", re.I)),
]

KEEP = {"\n", "\t", "\u200c", "\u200d"}

def _is_junk(ch: str) -> bool:
    if ch in KEEP or "\U000e0020" <= ch <= "\U000e007f":
        return False
    return ch in INVISIBLE_EXPLICIT or unicodedata.category(ch) in INVISIBLE_CATEGORIES

def parse_count(value: str) -> int:
    """Parse 1200, 1,200, 5K, 1.2M, 3 lakh, 1.5 cr. Returns 0 if blank or unclear."""
    m = re.fullmatch(r"\s*([\d,]*\.?\d+)\s*(k|m|b|l|lac|lakh|cr|crore)?\s*", str(value), re.I)
    if not m:
        return 0
    mult = {"": 1, "k": 1e3, "m": 1e6, "b": 1e9, "l": 1e5, "lac": 1e5, "lakh": 1e5, "cr": 1e7, "crore": 1e7}
    return int(round(float(m[1].replace(",", "")) * mult[(m[2] or "").lower()]))

def _clamp(value: float) -> float:
    return round(max(0.0, min(100.0, value)), 1)

def score_hook(hook: str) -> dict[str, Any]:
    text = hook.strip()
    words = WORD_RE.findall(text)
    count = len(words)
    length = 100 if 5 <= count <= 12 else _clamp(100 - abs(count - (5 if count < 5 else 12)) * 11)
    concrete = len(re.findall(r"\$?\d[\d,.]*%?|\b(?:zero|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million)\b", text, re.I))
    specificity = _clamp(35 + concrete * 24)
    stakes_words = {"stop", "wrong", "mistake", "lost", "cost", "fail", "failed", "never", "without", "risk", "secret", "truth", "waste", "banned", "problem",
                    "गलती", "गलत", "बंद", "नुकसान", "सच", "राज़", "कभी", "मत", "galti", "galat", "nuksan", "sach", "mat", "kabhi"}
    stakes = _clamp(45 + 18 * sum(1 for w in words if w.lower() in stakes_words))
    weak = ("hey ", "hi ", "hello", "today ", "in this video", "in today's video", "what's up", "welcome", "नमस्ते", "हेलो", "दोस्तों", "आज हम", "namaste", "doston", "dosto", "aaj hum", "aaj ham")
    frontload = 35 if text.lower().startswith(weak) else 90
    audience = 80 if re.search(r"\b(you|your|creators|founders|developers|parents|students|freelancers|aap|aapka|aapki|aapke|tum|tumhara)\b|(?:^|\s)(?:आप|तुम)", text, re.I) else 55
    scores = {"length": length, "specificity": specificity, "stakes": stakes, "frontload": frontload, "audience": audience}
    overall = _clamp(sum(scores.values()) / len(scores))
    formula = next((name for name, pattern in HOOK_FORMULAS if pattern.search(text)), "unclassified")
    flags = []
    if count > 12: flags.append("Hook may take longer than three seconds to deliver.")
    if text.lower().startswith(("stop scrolling", "don't scroll", "dont scroll")):
        flags.append("Avoid asking for attention; open with the payoff.")
    if re.search(r"\b(in this video|today i want to|i'm going to show)\b", text, re.I):
        flags.append("Remove the preamble and start at the useful point.")
    return {"score": overall, "verdict": "STRONG" if overall >= 80 else "OK" if overall >= 60 else "WEAK",
            "checks": scores, "word_count": count, "estimated_seconds": round(count / 2.75, 1),
            "formula": formula, "flags": flags,
            "limitation": "Heuristic quality checks only; not a predictor of reach or virality."}

def build_beats(script: str, target_seconds: int = 30, wpm: int = 165) -> dict[str, Any]:
    if not 10 <= target_seconds <= 180:
        raise ValueError("target_seconds must be between 10 and 180.")
    if not 80 <= wpm <= 240:
        raise ValueError("wpm must be between 80 and 240.")
    lines = [line.strip() for line in script.splitlines() if line.strip()]
    if not lines:
        raise ValueError("script cannot be empty.")
    beats, cursor = [], 0.0
    for index, line in enumerate(lines):
        duration = max(0.8, len(WORD_RE.findall(line)) / wpm * 60)
        role = "HOOK" if index == 0 else "CTA" if index == len(lines) - 1 else "MID"
        beats.append({"index": index + 1, "start_seconds": round(cursor, 1),
                      "duration_seconds": round(duration, 1), "role": role, "text": line})
        cursor += duration
    return {"word_count": sum(len(WORD_RE.findall(x)) for x in lines),
            "estimated_seconds": round(cursor, 1), "target_seconds": target_seconds,
            "wpm": wpm, "beats": beats,
            "warnings": (["Opening hook exceeds 3 seconds."] if beats[0]["duration_seconds"] > 3 else [])
                        + (["A beat exceeds 5 seconds; add a visual change or split it."]
                           if any(b["duration_seconds"] > 5 for b in beats) else [])
                        + (["Script is longer than target duration."] if cursor > target_seconds else [])}

def lint_caption(caption: str, keywords: list[str] | None = None, hashtag_cap: int = 5) -> dict[str, Any]:
    if not 1 <= hashtag_cap <= 30:
        raise ValueError("hashtag_cap must be between 1 and 30.")
    tags = re.findall(r"(?<!\w)#[\w\u0900-\u0963\u0966-\u097F]+", caption)
    first = caption[:125]
    words = WORD_RE.findall(caption)
    kw = keywords or []
    missing = [k for k in kw if k.casefold() not in caption.casefold()]
    ctas = re.findall(r"\b(comment|save|share|send|follow|DM|message|click|visit)\b|कमेंट|सेव|शेयर|फॉलो", caption, re.I)
    return {
        "characters": len(caption), "feed_preview_125_chars": first,
        "hashtag_count": len(tags), "hashtag_cap": hashtag_cap,
        "checks": {
            "length": {"pass": len(caption) <= 2200, "detail": f"{len(caption)}/2200 characters"},
            "hashtags": {"pass": len(tags) <= hashtag_cap, "detail": f"{len(tags)}/{hashtag_cap} hashtags"},
            "first_line": {"pass": len(first.strip()) >= 15, "detail": "Feed preview is the first 125 characters."},
            "keywords": {"pass": not missing, "missing": missing},
            "cta": {"pass": len(ctas) <= 2, "detected": ctas[:5]},
        },
        "word_count": len(words),
        "note": "Platform limits and ranking behaviour can change; verify current Instagram guidance before publishing."
    }

def humanize_text(text: str) -> dict[str, Any]:
    text_n = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = "".join(ch for ch in text_n if not _is_junk(ch))
    replacements = {"—": ",", "–": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "…": "..."}
    for old, new in replacements.items():
        cleaned = cleaned.replace(old, new)
    changes = []
    for phrase, replacement in SLOP.items():
        pattern = re.compile(re.escape(phrase), re.I)
        cleaned, n = pattern.subn(replacement, cleaned)
        if n: changes.append({"term": phrase, "replacement": replacement, "count": n})
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r" +([,.!?])", r"\1", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return {"text": cleaned, "changed": cleaned != text, "lexicon_changes": changes,
            "removed_invisible_characters": sum(1 for ch in text_n if _is_junk(ch)),
            "disclaimer": "Text cleanup is editorial assistance, not watermark removal or a guarantee of human authorship."}

def score_human(text: str) -> dict[str, Any]:
    words = WORD_RE.findall(text)
    n = max(1, len(words))
    sentences = [s for s in re.split(r"[.!?।\n]+", text) if s.strip()]
    lengths = [len(WORD_RE.findall(s)) for s in sentences] or [0]
    burst = _clamp(100 - (statistics.pstdev(lengths) if len(lengths) > 1 else 0) * 2)
    specific = _clamp(35 + 20 * len(re.findall(r"\d+|[A-Z][a-z]{2,}", text)) / n * 100)
    slop_count = sum(len(re.findall(re.escape(term), text, re.I)) for term in SLOP)
    slop = _clamp(100 - slop_count * 16)
    fingerprint = _clamp(100 - sum(text.count(x) for x in ["—", "…", "“", "”"]) * 12)
    pronouns = len(re.findall(r"\b(i|me|my|we|our|you|your|main|mera|meri|hum|aap|tum)\b|(?:^|\s)(?:मैं|मेरा|मेरी|हम|आप|तुम)", text, re.I))
    voice = _clamp(35 + pronouns / n * 180)
    checks = {"burstiness": burst, "specificity": specific, "slop_density": slop,
              "typography_fingerprint": fingerprint, "personal_voice_signals": voice}
    overall = _clamp(statistics.mean(checks.values()) * 0.6 + min(checks.values()) * 0.4)
    verdict = "PASS" if overall >= 70 and min(checks.values()) >= 55 else "REVIEW" if overall >= 50 else "FLAGGED"
    return {"score": overall, "verdict": verdict, "checks": checks,
            "note": "Local editorial heuristics only. This is not an AI detector and cannot establish authorship."}

def analyse_swipe_tsv(tsv: str) -> dict[str, Any]:
    reader = csv.DictReader(io.StringIO(tsv), delimiter="\t")
    required = {"views", "hook"}
    if not reader.fieldnames or not required.issubset({x.strip().lower() for x in reader.fieldnames}):
        raise ValueError("TSV must include headers: account, followers, median, views, hook.")
    rows = []
    for raw in reader:
        row = {str(k).strip().lower(): (v or "").strip() for k, v in raw.items() if k}
        views = parse_count(row.get("views", ""))
        base = parse_count(row.get("median", "")) or parse_count(row.get("followers", ""))
        if views and row.get("hook"):
            rows.append({"account": row.get("account", ""), "views": views, "baseline": base,
                         "outlier_multiple": round(views / base, 2) if base else None,
                         "hook": row["hook"], "hook_analysis": score_hook(row["hook"])})
    rows.sort(key=lambda r: r["outlier_multiple"] or 0, reverse=True)
    return {"count": len(rows), "baseline_method": "account median when supplied, otherwise follower count",
            "reels": rows, "caveat": "Hand-collected observations are directional evidence, not proof of causation."}

def profile_rubric() -> list[dict[str, Any]]:
    return [
        {"id":"search_name_field","points":12,"check":"Name field includes searchable role or niche keywords."},
        {"id":"bio_first_line","points":12,"check":"First line clearly identifies audience and outcome."},
        {"id":"bio_proof_offer","points":8,"check":"Bio includes credible proof or a specific offer."},
        {"id":"pinned_posts","points":10,"check":"Pinned posts cover proof, offer and introduction."},
        {"id":"link_destination","points":8,"check":"Bio link matches the promised next step."},
        {"id":"highlights","points":8,"check":"Highlights answer buyer questions and are organised."},
        {"id":"grid_legibility","points":8,"check":"Recent covers are legible at thumbnail size."},
        {"id":"profile_photo","points":6,"check":"Photo or logo is recognisable at small size."},
        {"id":"handle","points":6,"check":"Handle is readable and easy to remember."},
        {"id":"professional_setup","points":6,"check":"Professional category and contact details are appropriate."},
        {"id":"recent_activity","points":10,"check":"Recent posting and comment replies demonstrate activity."},
        {"id":"story_presence","points":6,"check":"Stories are used consistently where relevant."},
    ]

def validate_profile_scores(scores: dict[str, int]) -> dict[str, Any]:
    rubric = profile_rubric()
    allowed = {item["id"]: item["points"] for item in rubric}
    unknown = set(scores) - set(allowed)
    if unknown: raise ValueError(f"Unknown rubric keys: {', '.join(sorted(unknown))}")
    invalid = {k:v for k,v in scores.items() if not isinstance(v, int) or v < 0 or v > allowed[k]}
    if invalid: raise ValueError(f"Scores must be integers within each item's maximum: {invalid}")
    total = sum(scores.values())
    return {"score": total, "maximum": 100, "percentage": total, "unscored_items": [k for k in allowed if k not in scores],
            "rubric": rubric, "scores": scores}

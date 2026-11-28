"""Facts first, script second: a grounded case brief before any writing.

Previously the writer invented a script from memory and the fact-checker
softened whatever turned out to be wrong afterwards — which produces vague,
hedged narration. Here one free Gemini call with Google Search grounding
builds the case file FIRST (dated timeline, real names and roles, the record's
evidence, each theory with its fatal problem, what is still unexplained, and
archive search terms). The script prompt then works from that file, the
timeline graphic draws from it, and the archival asset lane searches with its
terms.

Fail-open: any provider/parse failure returns {} and the pipeline runs as
before.
"""
from __future__ import annotations

import json

import factcheck


def _prompt(topic: str) -> str:
    return f"""You are the lead researcher of a Hindi real-case investigation
documentary. Use Google Search. Build a factual case file for:

CASE / TOPIC: {topic}

Rules: only facts supported by reliable sources (official reports,
newspapers of record, academic work, established encyclopedias). If sources
disagree, say so in the fact itself. No speculation presented as fact.
Nothing graphic: describe findings, never injuries.

Return ONLY JSON (all values in ENGLISH except where noted):
{{
  "case_name": "common English name of the case",
  "one_line": "what happened, one plain sentence",
  "timeline": [{{"date": "YYYY or YYYY-MM-DD", "event": "short factual event"}}],
  "people": [{{"name": "real name", "role": "role in the case (e.g. captain, investigator)"}}],
  "key_facts": ["8-14 specific verifiable facts with numbers, names, places"],
  "evidence": [{{"item": "physical/documentary clue", "source": "where it is recorded"}}],
  "theories": [{{"theory": "name", "support": "best evidence for it", "problem": "the fact it cannot explain"}}],
  "unexplained": "what the record still cannot account for today",
  "archive_terms": ["6-10 ENGLISH search terms for REAL archival photos, documents, newspapers or film of this case: exact ship/aircraft names, named places, '<name> <year>', newspaper headline words"],
  "sources": ["titles of the main sources used"]
}}
Timeline: 4-10 entries, chronological. Keep every string short."""


def _clean(brief: dict) -> dict:
    def strs(items, limit, n=180):
        return [str(x)[:n] for x in (items or []) if str(x).strip()][:limit]

    timeline = []
    for row in (brief.get("timeline") or [])[:10]:
        if isinstance(row, dict) and str(row.get("date", "")).strip() \
                and str(row.get("event", "")).strip():
            timeline.append({"date": str(row["date"])[:20],
                             "event": str(row["event"])[:140]})
    people = [{"name": str(p.get("name", ""))[:60],
               "role": str(p.get("role", ""))[:60]}
              for p in (brief.get("people") or [])[:8]
              if isinstance(p, dict) and str(p.get("name", "")).strip()]
    evidence = [{"item": str(e.get("item", ""))[:140],
                 "source": str(e.get("source", ""))[:120]}
                for e in (brief.get("evidence") or [])[:8]
                if isinstance(e, dict) and str(e.get("item", "")).strip()]
    theories = [{"theory": str(t.get("theory", ""))[:80],
                 "support": str(t.get("support", ""))[:180],
                 "problem": str(t.get("problem", ""))[:180]}
                for t in (brief.get("theories") or [])[:5]
                if isinstance(t, dict) and str(t.get("theory", "")).strip()]
    return {
        "case_name": str(brief.get("case_name", ""))[:100],
        "one_line": str(brief.get("one_line", ""))[:240],
        "timeline": timeline,
        "people": people,
        "key_facts": strs(brief.get("key_facts"), 14),
        "evidence": evidence,
        "theories": theories,
        "unexplained": str(brief.get("unexplained", ""))[:300],
        "archive_terms": strs(brief.get("archive_terms"), 10, 60),
        "sources": strs(brief.get("sources"), 10, 120),
    }


def case_brief(topic: str, cfg: dict, api_key: str) -> dict:
    if not cfg.get("research", {}).get("enabled", True) or not api_key:
        return {}
    try:
        raw, urls = factcheck._grounded_json(_prompt(topic), cfg, api_key)
        brief = _clean(raw if isinstance(raw, dict) else {})
        if not (brief["key_facts"] or brief["timeline"]):
            print("[research] brief came back empty — writing without it")
            return {}
        brief["grounding_urls"] = urls[:12]
        print(f"[research] case brief: {len(brief['timeline'])} dated events, "
              f"{len(brief['key_facts'])} facts, {len(brief['theories'])} "
              f"theories, {len(brief['archive_terms'])} archive terms")
        return brief
    except Exception as exc:
        print(f"[research] brief skipped ({exc})")
        return {}


def prompt_block(brief: dict) -> str:
    """The case file as the writer sees it."""
    if not brief:
        return ""
    body = {k: brief[k] for k in ("case_name", "one_line", "timeline", "people",
                                  "key_facts", "evidence", "theories",
                                  "unexplained") if brief.get(k)}
    return f"""
CASE FILE (researched with web sources BEFORE writing — this is your record):
{json.dumps(body, ensure_ascii=False, indent=1)}
- Every name, date, number and finding in the narration must come from this
  file. If you need a detail that is not here, write around it — never invent.
- Use the theories exactly as recorded: each one's support AND its problem.
- The ending names the "unexplained" remainder honestly.
"""

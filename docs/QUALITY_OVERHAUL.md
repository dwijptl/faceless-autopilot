# 2026-11 Quality overhaul — from "stock montage" to "case file"

**Goal:** every episode should look and sound like a researched real-case
documentary, not a stock montage with a voice over it, without spending
more money than before.

## What changed

| Layer | Before | Now |
|---|---|---|
| Research | Script written from model memory; fact-check softened errors afterwards | `research.py` builds a grounded **case brief** first (timeline, people, evidence, theories + problems, unexplained, archive terms). Saved as `research_brief.json` |
| Script prompt | Science-era engines (simulation, "traveller", space loanwords, Mariana examples) mixed into case scripts | Case-only rules: clue counter, one thread, investigator voice, case vocabulary; FAILURES.md split into live rules + archive |
| Visual sources | Pexels for almost every beat; Commons only for rare "primary" beats and usually rejected by the cover-crop upscale check | **Archival-first** on every beat: Wikimedia Commons → Library of Congress → Internet Archive newsreel film → IA images, then Pexels. Licence filter (PD/CC0/CC BY/BY-SA only), relevance pre-filter, archival-aware vision check |
| Archival look | Records cropped to fill 16:9 | `ArchivalPhoto`: the whole record as a framed print over a blurred copy, slow push, `ARCHIVE · SOURCE` label |
| Graphics | None (media-only) | Five **case-file graphics** (document + stamp, timeline, clue tag, quote, theory verdict), 3–6 per video, word-synced, each ~5 s, every word spoken in narration |
| Grade | Near-neutral filter | One case-file grade over every source: desaturation, contrast, cool soft-light tint, vignette, animated film grain |
| Sound | Whoosh on every cut, synth bed | Silence on ordinary cuts, a low swell into reveal/urgent scenes, page-turn / thud / ticks on graphics; loud banner when `music/` is empty |
| Review | Scrub the full video | `storyboard.jpg`: every beat colour-coded by source (archival / stock / AI / fallback) + source mix in the release notes |
| Cost | Kling hero shots up to $1.20/video; 2 long videos/week | Hero shots **off**; AI hero poses off; **1 long video/week** (Thu) |

## Owner actions (only you can do these)

1. **Music:** add 10–15 dark ambient tracks to `music/` (see `music/README.md`).
2. Review each release with `storyboard.jpg` before watching.
3. Drop fresh YouTube Studio CSVs into `analytics/` — `learnings.md` is still
   from July.
4. Rotate the Gemini + Pexels keys (overdue since July, see PROJECT_LOG).

## Switches (config.yaml)

`archival.enabled / first / providers` · `research.enabled` ·
`case_graphics.enabled / seconds` · `hero_poses.enabled` ·
`hero_shots.enabled` · `sfx.scene_whoosh`. Re-enable Monday renders by adding
`,1` to the cron in `.github/workflows/make_video.yml`.

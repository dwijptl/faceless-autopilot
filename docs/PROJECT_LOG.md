# PROJECT LOG — SURAAGNAMA / faceless-autopilot

> Session tracker for humans and AI assistants (Claude, Codex). Read this
> before changing anything. Last updated: **2026-07-12** (Claude session).

## What this is

Fully automated faceless YouTube channel **SURAAGNAMA · सुरागनामा** (Hindi / हिन्दी):
science + geography "what if / hidden worlds" documentaries. GitHub Actions
renders everything in the cloud; the owner reviews each release and uploads
manually (auto-publish deliberately excluded for YouTube policy safety).

- Long-form 16:9 ~6 min — `Make Video` (Mon + Thu 10:30 IST)
- Shorts 9:16 ~25s — `Make Short` (Tue/Wed/Fri/Sat 10:30 IST)
- `Update Learnings` (Sun) — digests `analytics/` CSVs → `learnings.md`
- `Test Voice` — 1-min Sarvam voice check artifact
- `CI` — Python + Remotion checks on every push (**must stay green**)

**Cost/video:** ~₹15–20 long-form, ~₹2 short (Sarvam TTS) — everything else
free tier (Gemini, Pexels, Kokoro fallback, GitHub Actions public repo).
Optional: FAL_KEY (FLUX signature stills), ANTHROPIC_API_KEY (Claude scripts).

## Architecture (one line each)

`pipeline/run.py` orchestrates: topic (journey-scored) → Hindi script
(Claude/Gemini + critique pass + visual beats) → grounded fact-check → Sarvam
cloned voice (Kokoro fallback, reveal-pause pad) → STT word alignment →
map render → assets (FLUX/Gemini AI + Pexels, never-repeat `assets_used.json`,
vision QC) → hero attach → plain captions → SFX/music automation →
manifest (`props.json`) → Remotion render (MoviePy fallback) → −14 LUFS
mastering → quality report → thumbnail → release files (`metadata.md`,
`run_summary.json`, chapters, title/thumb alternates). `run_short.py` =
vertical variant. Remotion (`remotion/src/`): `Main`/`ShortMain`/`Thumb`
compositions with full-frame media, maps, plain captions, simple number
emphasis and fade transitions. There are no in-video cards, frames, HUDs,
lower thirds, CTAs, title treatments or visual-template fallbacks.

## Changelog

**Nov 27 — Quality overhaul: archival-first case files (Claude).** Grounded
case brief before the script (`research.py`); case-only prompt rules;
FAILURES.md live/archived split; archival-first assets (Commons, Library of
Congress, Internet Archive film/images — `archival.py`) with licence +
relevance + archival vision checks; `ArchivalPhoto` framed-print render with
source label; five word-synced case-file graphics (`remotion/src/casefile.tsx`);
one case-file grade (tint, vignette, film grain); quieter sound grammar with
graphic SFX; `storyboard.jpg` review sheet; hero shots + AI hero poses off;
long-form cadence 1/week. See `docs/QUALITY_OVERHAUL.md`.

**Sep 28 — Media-only presentation (Codex).** Removed the in-video motion
template library, alternate caption skins, scene frames, cards, HUDs, CTAs,
branded outro and programmatic fallback graphics. Long-form and Shorts now use
one documentary presentation: full-frame footage/images/maps, plain captions,
word-synced numbers when needed and soft fades. Missing media borrows the
nearest real asset; an episode-wide media outage fails before render.

**Jul 21 — Visual identity v2: 30 topic-driven style packs (Claude).**
`styles.ts` + new `pipeline/style_packs.py` (mirrored registries, synced by
`tests/test_style_packs.py`): 30 distinct looks (cosmos/abyss/archive/
neon-vice/medical/bazaar/...), each owning palette, Devanagari-safe font
pairing (new `fonts.ts`, ~28 Google families, lazy-loaded), one of 12
caption treatments, texture (grain/paper/halation/scanlines/vignette),
transition grammar, panel tint, per-pack AI-image wrapper + hero-shot
camera + SceneFrame/lower-third pools. Pack selection is now TOPIC-driven
(keyword affinity + last-8 no-repeat window in `styles_used*.txt`,
deterministic title-hash tie-break) replacing `done_count % N`. Per-video
seeded jitter: python (`render_jitter` — xfade/shot/overlay/captionY/
watermark) + renderer (`variation.ts` — caption pos/size, grade/texture
intensity, lower-third delay, word tilt) so same-pack videos never render
identically. `REMOTION_DISABLE_REMOTE_FONTS=1` renders offline on system
fonts. Same day, layout+motion+pacing DNA: every pack also owns its
LAYOUT (caption align left/center/right + height, lower-third corner
tl/tr/bl, overlay-card anchor left/center/right/high, watermark corner,
progress bar top/bottom/thick/none) and MOTION (caption entry
pop/fade/rise/slide, card spring calm/settle/snappy, Ken Burns energy
0.6-1.45) and PACING (style_packs.PACING: shot length, crossfade weight,
caption chunk size bent per pack via apply_pacing). 116 tests green.

**Jul 9 — Foundation (Claude).** Repo created via browser; base pipeline
(Gemini script, Kokoro TTS, Pexels, MoviePy→Remotion, Releases delivery);
first video same day. Remotion motion-design layer; visual originality
(visual_modes, style packs, asset log); learnings loop; Suraagnama brand
kit (`brand/`, generator script); Shorts pipeline.

**Jul 10–12 — Hindi edition + reliability (owner + Codex).** Sarvam bulbul:v3
cloned voice + STT caption alignment + Devanagari fonts; IST schedules;
grounded fact-check with hedging; draft-gating on voice fallback;
`quality_report` + `vision_qc` + `run_summary.json`; motion library + synth
SFX + music automation (delivery-driven); smoked-glass scenes; map scenes;
sentence-level visual beats; FLUX signature shots; karaoke captions; CI +
Test Voice workflows. Production: 3 long-form + 6 shorts released.

**Jul 12 — Retention passes (Claude, all CI-green).**
1. Review fixes: overlay graphics capped to ~5s impact windows (fade + un-dim
   + caption un-compact); NARRATIVE SPINE + 60/20/20 pacing rules; telemetry
   HUD style pack; long-form captions +15%.
2. Word-synced impact timing: `_impact_start()` matches Sarvam word timestamps
   so stat/kinetic/card/glass overlays enter on the spoken keyword
   (`impactStart` in manifest).
3. Custom transitions (`transitions.tsx`): zoomPunch + blurWhip (4-dir),
   mixed into per-pack `pickTransition` (long + shorts).
4. Long-form pass: delivery-driven camera (`CameraRig`: reveal push-in,
   urgent 15Hz jitter); `ParallaxKenBurns` for AI stills; YouTube chapters
   block in metadata; chapter tick marks on progress bar.
5. **Simulation engine:** script schema gains `premise`, `changing_variable`,
   per-scene escalating `milestone` {value,label,unit}, `hero_prompt`,
   `title_options`(5) + `thumb_options`(3); topic selection = 3 candidates
   scored on the visual-journey test; `MetricReadout` HUD interpolates the
   story metric continuously (all packs); hero still pinned to hook/reveal/
   payoff beats; scale-anchoring rule (Indian comparisons); 0.35s pre-reveal
   silence pad.

## Conventions for future sessions (IMPORTANT)

- **Fetch current files before editing** — multiple AIs work here. Use
  `raw.githubusercontent.com/<owner>/<repo>/<COMMIT_SHA>/path` (the `/main/`
  CDN path serves stale content). Never edit from a stale local copy.
- Every change: syntax-check (py_compile / esbuild), push, **verify CI green**
  (`actions?query=is:failure`).
- Fail-open philosophy: new features must degrade gracefully, never block a
  scheduled render.
- **Never** add self-hosted runners or patch-applying "publisher" workflows to
  this public repo (6 secrets exposed to workflow context).
- New manifest fields: read with `(x as any)` casts in TSX to keep CI's tsc
  happy without touching `Root.tsx` types.

## Pending — owner actions (in priority order)

1. **Rotate GEMINI + PEXELS keys** (exposed in a chat on Jul 9) and update
   repo secrets. Overdue.
2. Render a fresh long-form (`Make Video`) — nothing published yet uses the
   Jul 12 passes; judge the whole stack in one watch.
3. Publish backlog on cadence; per upload: Hindi language tag, SRT, chapters
   pasted, synthetic-content disclosure, brand assets on channel.
4. After ~2 weeks of uploads: drop Studio CSVs into `analytics/`.
5. Tune to taste (all one-liners): transition intensity (`transitions.tsx`
   constants), overlay window (`longform_quality.overlay_seconds`), HUD
   position, caption size.

## Deferred (data-gated — do NOT build yet)

8.5–9 min length for mid-rolls (after retention proves at 6 min; one config
line / learnings override) · thumbnail A/B via Studio Test & Compare ·
stateful multi-scene map journeys · voice upgrades · Remotion Lambda ·
more AI video generation · storyboard pre-render gate. Rule of thumb: next
upgrade should be chosen by retention curves, not brainstorming.

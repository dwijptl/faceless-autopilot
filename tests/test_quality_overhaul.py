"""2026-11 quality overhaul: archival lane, case graphics, research brief,
storyboard and sound-design contracts."""
import json
import os

from PIL import Image

import archival
import assets
import research
import script_gen
import sfx
import storyboard


class _Resp:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self._data


# ── licensing ───────────────────────────────────────────────────────────

def test_license_filter_accepts_only_monetization_safe_reuse():
    ok = ["Public domain", "No known restrictions on publication.",
          "CC0", "CC BY 4.0", "CC BY-SA 3.0",
          "http://creativecommons.org/publicdomain/mark/1.0/",
          "https://creativecommons.org/licenses/by-sa/4.0/"]
    bad = ["CC BY-NC 4.0", "CC BY-ND 2.0",
           "https://creativecommons.org/licenses/by-nc-sa/4.0/",
           "Publication may be restricted.", "All rights reserved", "", "GFDL"]
    assert all(archival.license_ok(t) for t in ok)
    assert not any(archival.license_ok(t) for t in bad)


def test_relevance_prefilter_needs_shared_meaningful_words():
    assert archival.relevant("Mary Celeste ship", "The brigantine Mary Celeste, 1861")
    assert not archival.relevant("Mary Celeste ship", "Sunset over a modern harbour")
    # stock modifiers never count as overlap
    assert not archival.relevant("aerial cinematic ocean", "Cinematic aerial view")


# ── providers parse real response shapes ────────────────────────────────

def test_loc_candidates_pick_largest_rights_clear_image(monkeypatch):
    data = {"results": [
        {"title": "Mary Celeste crew list, 1872", "original_format": ["photo, print, drawing"],
         "image_url": ["//cdn.loc.gov/a_150px.jpg",
                       "//cdn.loc.gov/a_r.jpg#h=640&w=425",
                       "//cdn.loc.gov/a_v.jpg#h=1024&w=680"],
         "rights_advisory": "No known restrictions on publication.",
         "url": "https://www.loc.gov/item/2001000001/"},
        {"title": "Mary Celeste replica", "original_format": ["photo"],
         "image_url": ["//cdn.loc.gov/b_v.jpg#h=1024&w=680"],
         "rights_advisory": "Publication may be restricted.",
         "url": "https://www.loc.gov/item/2/"},
        {"title": "Mary Celeste collection", "original_format": ["collection"],
         "image_url": ["//cdn.loc.gov/c.jpg#h=2000&w=2000"],
         "rights_advisory": "No known restrictions", "url": "x"},
    ]}
    monkeypatch.setattr(archival.requests, "get", lambda *a, **k: _Resp(data))
    found = archival.loc_candidates("Mary Celeste")
    assert len(found) == 1
    assert found[0]["url"] == "https://cdn.loc.gov/a_v.jpg"
    assert found[0]["id"] == "loc:2001000001"
    assert found[0]["attribution"]["artist"] == "Library of Congress"


def test_ia_film_candidates_require_pd_collection_and_h264(monkeypatch):
    search = {"response": {"docs": [
        {"identifier": "flight19news", "title": "Flight 19 navy search newsreel",
         "collection": ["prelinger"]},
        {"identifier": "otherfilm", "title": "Flight 19 fan film",
         "collection": ["opensource_movies"]},
    ]}}
    meta = {"flight19news": {"files": [
        {"name": "f19.mp4", "format": "h.264", "height": "480", "size": "9000",
         "length": "612.4"},
        {"name": "f19.ogv", "format": "Ogg Video"}],
        "metadata": {"licenseurl": "http://creativecommons.org/publicdomain/mark/1.0/"}},
        "otherfilm": {"files": [{"name": "o.mp4", "format": "h.264"}], "metadata": {}}}

    def fake_get(url, *a, **k):
        if "advancedsearch" in url:
            return _Resp(search)
        return _Resp(meta[url.rstrip("/").rsplit("/", 1)[-1]])

    monkeypatch.setattr(archival.requests, "get", fake_get)
    found = archival.ia_film_candidates("Flight 19 navy")
    assert [c["id"] for c in found] == ["iaf:flight19news"]
    assert found[0]["kind"] == "video" and found[0]["seconds"] == 612.4
    assert found[0]["url"].endswith("/flight19news/f19.mp4")


def test_archival_lane_off_unless_enabled():
    cfg = {"archival": {"enabled": False}, "video": {"width": 1920, "height": 1080}}
    assert not assets.archival_first(cfg)
    assert assets._archival_asset({"n": 1, "archive_terms": ["x"]}, "/tmp",
                                  set(), cfg) is None


def test_archive_terms_rotate_per_beat_and_fall_back_to_stock_terms():
    scene = {"archive_terms": ["A", "B"], "search_terms": ["stock1"]}
    assert assets._archive_terms(scene, 0) == ["A", "B", "stock1"]
    assert assets._archive_terms(scene, 1) == ["B", "A", "stock1"]
    assert assets._archive_terms({"search_terms": ["s"]}, 3) == ["s"]


def test_archival_stills_judged_by_contain_fit_not_cover(tmp_path):
    cfg = {"video": {"width": 1920, "height": 1080}, "qc": {"max_upscale": 1.25},
           "archival": {"max_still_upscale": 1.9}}
    portrait = tmp_path / "doc.jpg"
    Image.new("RGB", (700, 1000), (140, 130, 120)).save(portrait)
    assets.reset_episode_state()
    # cover-crop would need 2.7x and be rejected; a framed print is fine
    assert not assets._visual_ok(str(portrait), "image", "t", cfg)
    assets.reset_episode_state()
    assert assets._visual_ok(str(portrait), "image", "t", cfg, archival_media=True)
    tiny = tmp_path / "tiny.jpg"
    Image.new("RGB", (300, 220), (140, 130, 120)).save(tiny)
    assert not assets._visual_ok(str(tiny), "image", "t", cfg, archival_media=True)


# ── case graphics stay honest ───────────────────────────────────────────

NARR = ("1872 में जहाज़ मिला। सुराग नंबर 3: रस्सी कटी हुई थी। 7 नवंबर को जहाज़ "
        "निकला और 4 दिसंबर को खाली मिला।")


def test_case_graphic_drops_numbers_the_voice_never_says():
    g = script_gen._normalize_case_graphic({
        "type": "timeline", "events": [
            {"date": "7 Nov", "label": "रवाना"},
            {"date": "4 Dec", "label": "खाली मिला"},
            {"date": "25 Nov", "label": "आख़िरी लॉग"}]}, NARR)
    assert [e["date"] for e in g["events"]] == ["7 Nov", "4 Dec"]
    clue = script_gen._normalize_case_graphic(
        {"type": "clue", "number": 3, "title": "रस्सी कटी हुई थी"}, NARR)
    assert clue["number"] == 3
    assert script_gen._normalize_case_graphic(
        {"type": "clue", "number": 9, "title": "x"}, NARR) == {}
    assert script_gen._normalize_case_graphic({"type": "hud"}, NARR) == {}
    doc = script_gen._normalize_case_graphic(
        {"type": "document", "title": "रिपोर्ट", "date": "1999", "verdict": "पुष्टि"}, NARR)
    assert doc["date"] == "" and doc["verdict"] == "पुष्टि"


def test_case_graphics_are_spaced_and_capped():
    scenes = [{"case_graphic": {"type": "clue"}} for _ in range(16)]
    script_gen._space_case_graphics(scenes)
    shown = [i for i, s in enumerate(scenes) if s["case_graphic"]]
    assert 0 not in shown and len(shown) <= 6
    assert all(b - a >= 2 for a, b in zip(shown, shown[1:]))


def test_evidence_scene_becomes_a_document_graphic():
    script = {"title": "t", "scenes": [
        {"narration": "शुरुआत", "visual_mode": "broll"},
        {"narration": "शुरुआत", "visual_mode": "broll"},
        {"narration": "1872 की जांच रिपोर्ट यही कहती है", "visual_mode": "evidence",
         "evidence": {"source": "Board of Trade inquiry", "headline": "जहाज़ सही हालत में था",
                      "date": "1872", "confidence": "पुष्टि"}},
    ]}
    out = script_gen._normalize(script, 3)
    g = out["scenes"][2]["case_graphic"]
    assert g["type"] == "document" and g["date"] == "1872" and g["verdict"] == "पुष्टि"


def test_failures_archive_is_not_injected(tmp_path):
    (tmp_path / "FAILURES.md").write_text("1. live rule\n\n## Archived\n- old scuba rule\n")
    text = script_gen.load_learnings(str(tmp_path))
    assert "live rule" in text and "scuba" not in text


# ── timing, sound, storyboard, research ────────────────────────────────

def test_case_graphic_enters_on_spoken_cue():
    import run
    sc = {"audio_duration": 20.0, "case_graphic": {"cue": "रस्सी कटी"},
          "word_times": [["सुराग", 1.0], ["नंबर", 1.4], ["रस्सी", 6.2], ["कटी", 6.6]]}
    start, dur = run._case_graphic_timing(sc, 5.2)
    assert abs(start - 6.05) < 1e-6 and dur == 5.2
    sc["case_graphic"]["cue"] = "कुछ और"
    start, _ = run._case_graphic_timing(sc, 5.2)
    assert abs(start - 4.4) < 1e-6
    assert run._case_graphic_timing({"audio_duration": 2.0}, 5.2) == (0.0, 0.0)


def test_sfx_marks_graphics_and_skips_whoosh_on_ordinary_cuts(tmp_path):
    cfg = {"sfx": {"enabled": True, "volume": 0.5, "scene_whoosh": False},
           "render": {"style_pack": "documentary"}}
    scenes = [{"start": 0.0, "visual_mode": "broll"},
              {"start": 10.0, "visual_mode": "broll", "delivery": "calm",
               "case_graphic": {"type": "clue", "start": 2.0, "duration": 5.0}},
              {"start": 20.0, "visual_mode": "broll", "delivery": "reveal"}]
    events = sfx.plan_events(scenes, cfg, str(tmp_path))
    paths = [e["path"] for e in events]
    assert "sfx_thud.wav" in paths and "sfx_swell.wav" in paths
    assert not any("whoosh" in p for p in paths)
    thud = next(e for e in events if e["path"] == "sfx_thud.wav")
    assert abs(thud["start"] - 12.05) < 1e-6


def test_storyboard_counts_sources(tmp_path):
    for name, color in (("a.jpg", (200, 10, 10)), ("b.jpg", (10, 200, 10))):
        Image.new("RGB", (640, 360), color).save(tmp_path / name)
    manifest = {"scenes": [
        {"n": 1, "visualMode": "map", "caseGraphic": {"type": "clue"},
         "visualBeats": [{"duration": 4, "assets": [{"path": "a.jpg", "kind": "image",
                                                     "source": "loc"}]},
                         {"duration": 4, "assets": [{"path": "b.jpg", "kind": "image"}]}]},
        {"n": 2, "assets": [{"path": "b.jpg", "kind": "image", "ai": True}],
         "audioDuration": 6}]}
    out = tmp_path / "sb.jpg"
    counts = storyboard.build(manifest, str(tmp_path), str(out))
    assert out.exists()
    assert counts["archival"] == 1 and counts["stock"] == 1 and counts["ai"] == 1


def test_research_brief_is_bounded_and_prompt_ready(monkeypatch):
    raw = {"case_name": "Mary Celeste", "timeline": [{"date": "1872", "event": "found"}] * 20,
           "key_facts": ["f"] * 30, "theories": [{"theory": "pirates", "support": "s",
                                                   "problem": "nothing stolen"}],
           "archive_terms": ["Mary Celeste ship"], "unexplained": "crew fate"}
    monkeypatch.setattr(research.factcheck, "_grounded_json",
                        lambda *a, **k: (raw, ["https://example.org"]))
    brief = research.case_brief("Mary Celeste", {"research": {"enabled": True}}, "key")
    assert len(brief["timeline"]) == 10 and len(brief["key_facts"]) == 14
    assert brief["grounding_urls"] == ["https://example.org"]
    block = research.prompt_block(brief)
    assert "CASE FILE" in block and "nothing stolen" in block
    assert research.case_brief("x", {"research": {"enabled": False}}, "key") == {}
    assert research.prompt_block({}) == ""

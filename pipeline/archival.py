"""Public-domain archival search: Library of Congress + Internet Archive.

A real-case channel lives or dies on authentic material: period photographs,
newspaper pages, documents and newsreel film. Generic stock footage of "a
snowy mountain" is what makes a channel read as an AI faceless channel.

This module only SEARCHES and returns candidates; `assets.py` downloads them,
runs the local + vision checks and records attribution. Every provider is
keyless, free and fail-open: any network/parse problem returns [] and the
pipeline continues to the next source.

Candidate shape (all providers):
    {"provider": "loc" | "ia_image" | "ia_film",
     "id": "<stable id for assets_used.json>",
     "url": "<direct media URL>",
     "kind": "image" | "video",
     "title": str, "seconds": float | None,
     "attribution": {title, artist, license, licenseUrl, sourceUrl}}

Licensing policy (monetized channel): accept only material marked public
domain / "no known restrictions", or CC licenses that allow commercial reuse
and modification (CC0, CC BY, CC BY-SA). NonCommercial and NoDerivatives are
always rejected — the renderer crops, grades and animates every asset.
"""
from __future__ import annotations

import re

import requests

HEADERS = {
    "User-Agent": "SuraagnamaFacelessAutopilot/1.0 (documentary archival search; "
                  "github.com/dwijptl/faceless-autopilot)"
}
LOC_SEARCH = "https://www.loc.gov/photos/"
IA_SEARCH = "https://archive.org/advancedsearch.php"
IA_METADATA = "https://archive.org/metadata/{id}"
IA_DOWNLOAD = "https://archive.org/download/{id}/{name}"

# Public-domain newsreel/film collections whose items are overwhelmingly
# rights-cleared for reuse. Anything else must carry an explicit licenseurl.
IA_FILM_COLLECTIONS = ("prelinger", "prelinger_library", "universal_newsreels",
                       "newsandpublicaffairs")

_STOP = {"the", "a", "an", "of", "in", "on", "at", "and", "or", "to", "with",
         "for", "by", "from", "aerial", "cinematic", "drone", "close", "up",
         "macro", "dramatic", "footage", "photo", "image", "old", "vintage",
         "historical", "archival", "archive"}


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", str(text).lower())
            if len(t) > 2 and t not in _STOP}


def relevant(query: str, title: str, min_overlap: int = 1) -> bool:
    """Cheap pre-filter so obviously unrelated hits never spend a vision call.

    Archive titles are descriptive ("Crew of the Mary Celeste, 1872"), so a
    candidate must share at least one meaningful word with the query (two when
    the query is long enough to demand it).
    """
    q = tokens(query)
    if not q:
        return False
    need = min(max(min_overlap, 2 if len(q) >= 4 else 1), len(q))
    return len(q & tokens(title)) >= need


def license_ok(text: str) -> bool:
    """True only for licenses safe for monetized, modified reuse."""
    t = str(text or "").lower()
    if not t:
        return False
    if re.search(r"\bnc\b|non-?commercial|by-nc|/nc|\bnd\b|no-?deriv|by-nd|/nd",
                 t):
        return False
    if ("no known restrictions" not in t
            and re.search(r"restrict|permission|copyright(ed)? by|all rights", t)):
        return False
    return bool(
        "publicdomain" in t or "public domain" in t or "public-domain" in t
        or "no known restrictions" in t or "cc0" in t or "zero/1.0" in t
        or re.search(r"licenses/by(-sa)?/", t)
        or re.search(r"\bcc[- ]by(-sa)?\b", t))


def _first(value) -> str:
    if isinstance(value, list):
        return str(value[0]) if value else ""
    return str(value or "")


def _url(raw: str) -> str:
    raw = str(raw or "").split("#", 1)[0].strip()
    if raw.startswith("//"):
        return "https:" + raw
    return raw


def _loc_size(raw: str) -> int:
    match = re.search(r"#h=(\d+)&w=(\d+)", str(raw))
    return max(int(match.group(1)), int(match.group(2))) if match else 0


# ── Library of Congress (Prints & Photographs, newspapers, documents) ────

def loc_candidates(query: str, limit: int = 6, min_side: int = 640,
                   timeout: int = 30) -> list[dict]:
    """Search loc.gov photos; keep large, rights-clear, query-relevant hits."""
    try:
        response = requests.get(
            LOC_SEARCH,
            params={"q": query, "fo": "json", "c": 25, "at": "results"},
            headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        results = response.json().get("results") or []
    except Exception as exc:
        print(f"[archival] LoC search failed for '{query}': {exc}")
        return []
    out = []
    for item in results:
        if not isinstance(item, dict):
            continue
        fmt = " ".join(str(f) for f in (item.get("original_format") or []))
        if "collection" in fmt or "web page" in fmt:
            continue
        title = _first(item.get("title"))
        if not relevant(query, title + " " + " ".join(
                str(s) for s in (item.get("subject") or [])[:6])):
            continue
        images = [u for u in (item.get("image_url") or []) if u]
        if not images:
            continue
        best = max(images, key=_loc_size)
        if _loc_size(best) and _loc_size(best) < min_side:
            continue
        rights = " ".join(_first(item.get(k)) for k in
                          ("rights_advisory", "rights_information", "rights"))
        if item.get("access_restricted") is True or not license_ok(rights):
            continue
        item_url = _url(item.get("url") or item.get("id") or "")
        ident = re.sub(r"\W+", "_", item_url.rstrip("/").rsplit("/", 1)[-1]
                       or title)[:60]
        out.append({
            "provider": "loc", "id": f"loc:{ident}", "url": _url(best),
            "kind": "image", "title": title, "seconds": None,
            "attribution": {
                "title": title[:160],
                "artist": "Library of Congress",
                "license": "No known restrictions / public domain",
                "licenseUrl": "https://www.loc.gov/legal/",
                "sourceUrl": item_url,
            },
        })
        if len(out) >= limit:
            break
    return out


# ── Internet Archive (images + public-domain newsreel film) ──────────────

def _ia_search(query: str, mediatype: str, extra: str, rows: int,
               timeout: int) -> list[dict]:
    clean = re.sub(r'["():\\]', " ", query).strip()
    q = f"({clean}) AND mediatype:({mediatype}){extra}"
    try:
        response = requests.get(
            IA_SEARCH,
            params={"q": q, "fl[]": ["identifier", "title", "licenseurl",
                                     "collection", "rights"],
                    "rows": rows, "output": "json", "sort[]": "downloads desc"},
            headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        return response.json().get("response", {}).get("docs") or []
    except Exception as exc:
        print(f"[archival] Internet Archive search failed for '{query}': {exc}")
        return []


def _ia_files(identifier: str, timeout: int) -> tuple[list[dict], dict]:
    try:
        response = requests.get(IA_METADATA.format(id=identifier),
                                headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        return list(data.get("files") or []), dict(data.get("metadata") or {})
    except Exception as exc:
        print(f"[archival] IA metadata failed for {identifier}: {exc}")
        return [], {}


def _ia_rights_ok(doc: dict, meta: dict, film: bool) -> bool:
    lic = " ".join(_first(x) for x in (doc.get("licenseurl"),
                                       meta.get("licenseurl"),
                                       doc.get("rights"), meta.get("rights")))
    if lic.strip():
        return license_ok(lic)
    if film:
        cols = {str(c).lower() for c in (doc.get("collection") or [])}
        return bool(cols & set(IA_FILM_COLLECTIONS))
    return False


def ia_image_candidates(query: str, limit: int = 4,
                        timeout: int = 30) -> list[dict]:
    docs = _ia_search(query, "image",
                      " AND licenseurl:(*publicdomain* OR *creativecommons*)",
                      rows=12, timeout=timeout)
    out = []
    for doc in docs:
        ident = str(doc.get("identifier") or "")
        title = _first(doc.get("title"))
        if not ident or not relevant(query, title):
            continue
        files, meta = _ia_files(ident, timeout)
        if not _ia_rights_ok(doc, meta, film=False):
            continue
        jpgs = [f for f in files
                if str(f.get("format", "")).upper() in ("JPEG", "PNG")
                and str(f.get("source", "")) == "original"]
        if not jpgs:
            continue
        best = max(jpgs, key=lambda f: int(str(f.get("size") or 0) or 0))
        out.append({
            "provider": "ia_image", "id": f"ia:{ident}",
            "url": IA_DOWNLOAD.format(id=ident, name=best["name"]),
            "kind": "image", "title": title, "seconds": None,
            "attribution": {
                "title": title[:160],
                "artist": _first(meta.get("creator")) or "Internet Archive",
                "license": "Public domain / CC (see source)",
                "licenseUrl": _first(doc.get("licenseurl")
                                     or meta.get("licenseurl")),
                "sourceUrl": f"https://archive.org/details/{ident}",
            },
        })
        if len(out) >= limit:
            break
    return out


def _runtime_seconds(raw) -> float | None:
    text = _first(raw).strip()
    if not text:
        return None
    try:
        parts = [float(p) for p in text.split(":")]
    except ValueError:
        match = re.search(r"(\d+(?:\.\d+)?)", text)
        return float(match.group(1)) * (60 if "min" in text else 1) if match else None
    seconds = 0.0
    for part in parts:
        seconds = seconds * 60 + part
    return seconds


def ia_film_candidates(query: str, limit: int = 3,
                       timeout: int = 30) -> list[dict]:
    """Public-domain newsreel / documentary film with an H.264 derivative."""
    cols = " OR ".join(IA_FILM_COLLECTIONS)
    docs = _ia_search(query, "movies", f" AND collection:({cols})",
                      rows=10, timeout=timeout)
    out = []
    for doc in docs:
        ident = str(doc.get("identifier") or "")
        title = _first(doc.get("title"))
        if not ident or not relevant(query, title):
            continue
        files, meta = _ia_files(ident, timeout)
        if not _ia_rights_ok(doc, meta, film=True):
            continue
        mp4s = [f for f in files if str(f.get("name", "")).lower().endswith(".mp4")
                and ("h.264" in str(f.get("format", "")).lower()
                     or "mpeg4" in str(f.get("format", "")).lower())]
        if not mp4s:
            continue
        # prefer the highest-resolution derivative that is not gigantic
        best = max(mp4s, key=lambda f: (int(str(f.get("height") or 0) or 0),
                                        -int(str(f.get("size") or 0) or 0)))
        seconds = _runtime_seconds(best.get("length") or meta.get("runtime"))
        out.append({
            "provider": "ia_film", "id": f"iaf:{ident}",
            "url": IA_DOWNLOAD.format(id=ident, name=best["name"]),
            "kind": "video", "title": title, "seconds": seconds,
            "attribution": {
                "title": title[:160],
                "artist": _first(meta.get("creator")) or "Internet Archive",
                "license": "Public domain (archival film)",
                "licenseUrl": _first(doc.get("licenseurl")
                                     or meta.get("licenseurl")),
                "sourceUrl": f"https://archive.org/details/{ident}",
            },
        })
        if len(out) >= limit:
            break
    return out


PROVIDERS = {
    "loc": loc_candidates,
    "ia_image": ia_image_candidates,
    "ia_film": ia_film_candidates,
}

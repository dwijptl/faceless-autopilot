"""Storyboard contact sheet — the 2-minute pre-upload visual review.

One JPG with a thumbnail of every visual beat in order, colour-coded by
source (green = archival record, blue = stock, amber = AI, red = borrowed
fallback) and marked where a case-file graphic or map appears. The owner can
see in seconds whether the episode looks like a documentary or a stock
montage, without scrubbing a 10-minute file. Fail-open: never blocks a run.
"""
from __future__ import annotations

import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

TILE_W, TILE_H = 320, 180
COLS = 6
PAD = 10
LABEL_H = 26
COLORS = {
    "archival": (46, 204, 113),
    "stock": (52, 152, 219),
    "ai": (255, 176, 32),
    "fallback": (231, 76, 60),
    "none": (90, 90, 90),
}


def _font(size: int):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _frame(path: str, kind: str):
    try:
        if kind == "image":
            img = Image.open(path).convert("RGB")
        else:
            tmp = path + ".sb.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.8", "-i", path,
                            "-frames:v", "1", "-q:v", "4", "-y", tmp],
                           capture_output=True, timeout=60, check=True)
            img = Image.open(tmp).convert("RGB")
            os.remove(tmp)
        img.thumbnail((TILE_W * 2, TILE_H * 2))
        # cover-crop to the tile
        scale = max(TILE_W / img.width, TILE_H / img.height)
        img = img.resize((max(int(img.width * scale), TILE_W),
                          max(int(img.height * scale), TILE_H)))
        left = (img.width - TILE_W) // 2
        top = (img.height - TILE_H) // 2
        return img.crop((left, top, left + TILE_W, top + TILE_H))
    except Exception:
        return None


def _bucket(asset: dict) -> str:
    if not asset:
        return "none"
    if asset.get("borrowedFallback") or asset.get("fallback"):
        return "fallback"
    if asset.get("ai"):
        return "ai"
    if asset.get("source") in ("wikimedia", "loc", "ia_image", "ia_film", "nasa"):
        return "archival"
    return "stock"


def build(manifest: dict, workdir: str, out_path: str) -> dict:
    """Write the contact sheet; return the source-mix counts."""
    tiles = []
    for sc in manifest.get("scenes", []):
        beats = sc.get("visualBeats") or [{"assets": sc.get("assets") or [],
                                           "duration": sc.get("audioDuration")}]
        gfx = (sc.get("caseGraphic") or {}).get("type", "")
        for b_i, beat in enumerate(beats):
            pool = beat.get("assets") or sc.get("assets") or []
            asset = pool[0] if pool else {}
            tag = ""
            if b_i == 0 and sc.get("visualMode") == "map":
                tag = "MAP"
            if b_i == 0 and gfx:
                tag = (tag + " " if tag else "") + gfx.upper()
            tiles.append((sc.get("n"), b_i + 1, asset, tag,
                          float(beat.get("duration") or 0)))
    counts = {k: 0 for k in COLORS}
    if not tiles:
        return counts
    rows = (len(tiles) + COLS - 1) // COLS
    header = 54
    sheet = Image.new("RGB", (PAD + COLS * (TILE_W + PAD),
                              header + PAD + rows * (TILE_H + LABEL_H + PAD)),
                      (14, 16, 20))
    draw = ImageDraw.Draw(sheet)
    small = _font(15)
    for i, (n, b, asset, tag, dur) in enumerate(tiles):
        bucket = _bucket(asset)
        counts[bucket] += 1
        x = PAD + (i % COLS) * (TILE_W + PAD)
        y = header + PAD + (i // COLS) * (TILE_H + LABEL_H + PAD)
        path = os.path.join(workdir, str(asset.get("path", ""))) if asset else ""
        img = _frame(path, asset.get("kind", "image")) if path and os.path.exists(path) else None
        if img:
            sheet.paste(img, (x, y))
        else:
            draw.rectangle([x, y, x + TILE_W, y + TILE_H], fill=(40, 40, 40))
        draw.rectangle([x, y, x + TILE_W - 1, y + TILE_H - 1],
                       outline=COLORS[bucket], width=4)
        label = f"S{n}.{b}  {bucket.upper()}  {dur:.1f}s"
        draw.text((x + 4, y + TILE_H + 4), label, fill=COLORS[bucket], font=small)
        if tag:
            tw = draw.textlength(tag, font=small)
            draw.rectangle([x + TILE_W - tw - 14, y + 6, x + TILE_W - 6, y + 28],
                           fill=(0, 0, 0))
            draw.text((x + TILE_W - tw - 10, y + 8), tag, fill=(255, 255, 255),
                      font=small)
    total = max(sum(counts.values()), 1)
    summary = "   ".join(f"{k.upper()} {v} ({v * 100 // total}%)"
                         for k, v in counts.items() if v)
    draw.text((PAD, 14), f"STORYBOARD   {summary}",
              fill=(235, 235, 235), font=_font(22))
    sheet.save(out_path, quality=82)
    print(f"[storyboard] {len(tiles)} beats -> {os.path.basename(out_path)} "
          f"({summary})")
    return counts


def safe_build(manifest: dict, workdir: str, out_path: str) -> dict:
    try:
        return build(manifest, workdir, out_path)
    except Exception as exc:
        print(f"[storyboard] skipped ({exc})")
        return {}

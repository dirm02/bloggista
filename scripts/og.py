#!/usr/bin/env python3
"""Generate per-post Open Graph cards and wire them into front matter.

For every _posts/*.md and _links/*.md that has no `image:` key:
  - render assets/og/<slug>.png (1200x630, dark, typographic)
  - insert `image: /assets/og/<slug>.png` so jekyll-seo-tag emits og:image

    python3 scripts/og.py            # generate missing
    python3 scripts/og.py --force    # re-render everything

No network, no LLM. Uses DejaVu (bundled with most distros).
"""
import argparse
import glob
import os
import re
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets", "og")
W, H = 1200, 630

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

BG = (17, 17, 17)
FG = (240, 240, 240)
MUTED = (150, 150, 150)
ACCENT = (250, 204, 21)  # amber, matches the brutalist theme's highlight


def read_front_matter(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^(\w+):\s*(.*)$", line)
        if kv:
            fm[kv.group(1)] = kv.group(2).strip().strip('"').strip("'")
    return fm, text[m.end():]


def write_front_matter(path, fm, body):
    lines = ["---"]
    for k, v in fm.items():
        if k in ("tags",):
            lines.append(f"{k}: {v}")
        elif re.search(r"[:#]", v):
            lines.append(f'{k}: "{v}"')
        else:
            lines.append(f"{k}: {v}")
    lines.append("---")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n\n" + body.lstrip("\n"))


def card(title, subtitle, kicker, out_path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # accent bar
    d.rectangle([0, 0, W, 10], fill=ACCENT)

    f_kick = ImageFont.truetype(FONT_REG, 30)
    f_title = ImageFont.truetype(FONT_BOLD, 64)
    f_sub = ImageFont.truetype(FONT_REG, 30)

    d.text((72, 70), kicker.upper(), font=f_kick, fill=ACCENT)

    # wrap title to fit width
    max_chars = 28
    lines = textwrap.wrap(title, width=max_chars)[:4]
    y = 150
    for ln in lines:
        d.text((72, y), ln, font=f_title, fill=FG)
        y += 78

    if subtitle:
        sub_lines = textwrap.wrap(re.sub(r"\s+", " ", subtitle), width=62)
        if len(sub_lines) > 2:
            sub_lines = sub_lines[:2]
            sub_lines[-1] = sub_lines[-1][:59].rstrip() + "…"
        y = H - 150
        for ln in sub_lines:
            d.text((72, y), ln, font=f_sub, fill=MUTED)
            y += 40

    d.text((72, H - 62), "Freedome/Power", font=f_kick, fill=MUTED)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    made, skipped = [], []

    for path in sorted(glob.glob(os.path.join(ROOT, "_posts", "*.md")) +
                       glob.glob(os.path.join(ROOT, "_links", "*.md"))):
        fm, body = read_front_matter(path)
        if not fm:
            continue
        slug = os.path.splitext(os.path.basename(path))[0]
        out = os.path.join(OUT_DIR, slug + ".png")
        have = fm.get("image", "")
        if have and os.path.exists(os.path.join(ROOT, have.lstrip("/"))) and not a.force:
            skipped.append(slug)
            continue

        kicker = fm.get("source") or ("Post" if "_posts" in path else "Link")
        subtitle = fm.get("description") or ""
        if not subtitle:
            first = [l for l in body.splitlines() if l.strip() and not l.startswith(("#", "-", "|"))]
            subtitle = re.sub(r"[*_`\[\]]", "", first[0]) if first else ""
        card(fm.get("title", slug), subtitle, kicker, out)

        fm["image"] = f"/assets/og/{slug}.png"
        write_front_matter(path, fm, body)
        made.append(slug)

    print(f"generated {len(made)}, already had one {len(skipped)}")
    for s in made:
        print("  +", s)


if __name__ == "__main__":
    sys.exit(main())

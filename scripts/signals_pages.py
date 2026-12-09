#!/usr/bin/env python3
"""Render the /signal/ section: one dated folder per day, newest first.

    python3 scripts/signals_pages.py --label Signal_9_Dec_26

Writes:
    signal/index.html                 <- every dated run, newest first
    signal/<label>/index.html         <- that day's items, grouped by subreddit

Same folder-by-date convention as /trends/, so the two sections read the same way
and a pattern can be spotted across days rather than inside one page.
"""
from __future__ import annotations

import argparse
import json
import os
import re

from sitecfg import fix

BLOG = "/opt/data/projects/bloggista"
DATA = os.path.join(BLOG, "_data", "signals.json")

_MONTH = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}

KIND_LABEL = {
    "risk": ("Risk", "#b02a37"),
    "question": ("Question", "#0d6efd"),
    "launch": ("Launch", "#198754"),
    "discussion": ("Discussion", "#6c757d"),
}


def label_to_date(label: str) -> str:
    m = re.match(r"Signal_(\d{1,2})_([A-Za-z]{3})_(\d{2})", label)
    if not m:
        return label.replace("Signal_", "").replace("_", " ")
    return f"{int(m.group(1))} {m.group(2).title()} 20{m.group(3)}"


def label_key(label: str):
    m = re.match(r"Signal_(\d{1,2})_([A-Za-z]{3})_(\d{2})", label)
    if not m:
        return (0, 0, 0)
    return (int(m.group(3)), _MONTH.get(m.group(2).title(), 0), int(m.group(1)))


def write_page(path: str, title: str, body: str, date_iso: str, permalink: str | None = None):
    fm = f'---\nlayout: default\ntitle: "{title}"\ndate: {date_iso}\n'
    if permalink:
        fm += f"permalink: {permalink}\n"
    fm += "---\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(fix(fm) + fix(body))


def esc(text: str) -> str:
    return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def run_page(label: str, run: dict) -> str:
    pretty = label_to_date(label)
    items = run.get("items") or []
    themes = run.get("themes") or {}

    theme_html = ""
    if themes:
        chips = " ".join(
            f'<span class="badge rounded-pill" style="background:#1f2a44;border:1px solid #33415c;'
            f'color:#c9d4e8;font-weight:500">{esc(k)} · {v}</span>'
            for k, v in list(themes.items())[:8])
        theme_html = f'''
  <section class="mb-4">
    <h2 class="mt-4">Themes today</h2>
    <p class="text-muted small mb-2">Keyword counts across every kept post. Watch these move between days — that movement is the pattern.</p>
    <p>{chips}</p>
  </section>'''

    groups: dict[str, list[dict]] = {}
    for it in items:
        groups.setdefault(it["sub"], []).append(it)

    blocks = []
    for sub, rows in groups.items():
        cards = []
        for it in rows:
            kind, colour = KIND_LABEL.get(it.get("kind"), ("Discussion", "#6c757d"))
            title = esc(it.get("title") or "")
            url = it.get("url") or "#"
            cards.append(f'''
    <li class="mb-3 pb-3 border-bottom" style="list-style:none">
      <a href="{esc(url)}" target="_blank" rel="noopener" style="font-weight:600">{title}</a>
      <div class="small text-muted mt-1">
        <span class="badge" style="background:{colour}">{kind}</span>
        {it.get('likes', 0):,} upvotes · {it.get('comments', 0):,} comments
        {(' · ' + ', '.join(it.get('themes') or [])) if it.get('themes') else ''}
      </div>
    </li>''')
        blocks.append(f'''
  <h2 class="mt-5" id="{re.sub(r'[^a-z]', '', sub.lower())}">{esc(sub)} <span class="small text-muted">{len(rows)} posts</span></h2>
  <ul class="ps-0">{''.join(cards)}</ul>''')

    jump = " · ".join(f'<a href="#{re.sub(r"[^a-z]", "", s.lower())}">{esc(s)}</a>' for s in groups)

    return f'''<div class="page">
  <p class="text-muted small mb-1"><a href="/signal/">← all signal runs</a> · <a href="/trends/">trending runs →</a></p>
  <h1 class="page-title">{pretty}</h1>
  <p class="text-muted">{len(items)} posts kept from {esc(', '.join(run.get('subs') or []))}.
  Risks, questions and launches only — memes and screenshots are dropped because they carry no demand signal.</p>
  <p class="small">Jump to: {jump}</p>
{theme_html}
{''.join(blocks)}
</div>'''


def index_page(runs: dict) -> str:
    ordered = sorted(runs.keys(), key=label_key, reverse=True)
    cards = []
    for label in ordered:
        run = runs[label]
        themes = ", ".join(list((run.get("themes") or {}).keys())[:4])
        cards.append(f'''
  <div class="blog-card mb-3">
    <h3 class="blog-card-title mb-1"><a href="/signal/{label}/">{label_to_date(label)}</a></h3>
    <div class="text-muted small">{len(run.get('items') or [])} posts
      {(' · ' + esc(themes)) if themes else ''}</div>
  </div>''')
    return f'''<div class="page">
  <h1 class="page-title">Signal</h1>
  <p class="text-muted">What the communities I trust are arguing about, pulled daily from Reddit and kept by date.
  No memes, no screenshots — risks, questions and launches, because those are the things that turn into products.</p>
  <p class="small text-muted">Newest run first. Each folder holds one day.</p>
  <p class="mb-4"><a href="/signal/gaps/"><strong>Gaps →</strong></a>
    <span class="text-muted small">the same posts, filtered to people asking for a tool that does not exist yet</span></p>
  {''.join(cards)}
</div>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="", help="only rebuild one run folder")
    a = ap.parse_args()

    data = json.load(open(DATA))
    runs = data.get("runs") or {}
    if not runs:
        raise SystemExit("no runs in _data/signals.json — run signal_fetch.py first")

    labels = [a.label] if a.label else list(runs.keys())
    for label in labels:
        if label not in runs:
            raise SystemExit(f"unknown label {label}")
        run = runs[label]
        out = os.path.join(BLOG, "signal", label, "index.html")
        write_page(out, label_to_date(label), run_page(label, run), run.get("date", "2026-12-09"),
                   permalink=f"/signal/{label}/")
        print(f"wrote {out}")

    write_page(os.path.join(BLOG, "signal", "index.html"), "Signal",
               index_page(runs), "2026-12-09", permalink="/signal/")
    print(f"wrote {os.path.join(BLOG, 'signal', 'index.html')} ({len(runs)} runs)")


if __name__ == "__main__":
    main()

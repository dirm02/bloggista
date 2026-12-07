#!/usr/bin/env python3
"""Publish the per-list picks as pages: /picks/ plus one page per shelf.

Reads reports/list_picks.json (from scripts/list_picks.py) and writes, under the blog:

    picks/index.html          every shelf, most candidates first
    picks/<slug>.html         NEW candidates for that shelf, then REMINDERS
                              (repos the owner already has that are moving)

Thumbnails are GitHub's own repo cards, so no screenshots and no rate limits.
"""
import argparse
import json

from sitecfg import fix
import os
import re
from datetime import datetime, timezone

BLOG = "/opt/data/projects/bloggista"
SRC = "/opt/data/projects/trending-bundle/reports/list_picks.json"
BASE = "/bloggista/picks"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def card(it, extra=""):
    desc = (it.get("desc") or "").replace("|", " ").strip()
    cur, stars = it.get("curators") or 0, it.get("stars") or 0
    fit = it.get("fit")
    meta = f"{cur} curators · {stars:,}★" if cur else f"{stars:,}★"
    if fit is not None:
        meta += f" · fit {fit:.2f}"
    return f'''    <div class="col-12 col-sm-6 col-md-4 col-lg-3 mb-4">
      <a href="{it['url']}" target="_blank" rel="noopener" class="blog-card text-decoration-none">
        <div class="blog-card-image">
          <img src="https://opengraph.githubassets.com/1/{it['repo']}" alt="{it['repo']}" loading="lazy"
               onerror="this.src='/bloggista/assets/images/portfolio-placeholder.svg'"/>
        </div>
        <div class="blog-card-content">
          <h3 class="blog-card-title">{it['repo']}</h3>
          <p class="blog-card-date">{meta}{extra}</p>
          <p class="blog-card-excerpt">{desc[:150]}</p>
        </div>
      </a>
    </div>'''


def page(path, title, body, date_iso, permalink=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fm = f'---\nlayout: default\ntitle: "{title}"\ndate: {date_iso}\n'
    if permalink:
        fm += f"permalink: {permalink}\n"   # Pages serves .html as a directory otherwise
    fm += "---\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(fix(fm) + fix(body))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=SRC)
    a = ap.parse_args()

    d = json.load(open(a.src))
    picks = d.get("picks", {})
    reminders = d.get("reminders", [])
    date_iso = (d.get("generated_at") or datetime.now(timezone.utc).isoformat())[:10]
    run = d.get("run", "")

    shelf_src = {n: picks.get(n, []) for n in d["lists"]} if d.get("lists") else dict(picks)
    by_list = {name: {"new": items, "reminders": [r for r in reminders if r.get("list") == name]}
               for name, items in shelf_src.items()}
    for r in reminders:
        by_list.setdefault(r["list"], {"new": [], "reminders": []})
        if r not in by_list[r["list"]]["reminders"]:
            by_list[r["list"]]["reminders"].append(r)

    for name, buckets in by_list.items():
        new_cards = "\n".join(card(it) for it in buckets["new"]) or \
            '<p class="text-muted">Nothing new routed here this run.</p>'
        rem_rows = "\n".join(
            f'<li class="mb-1"><a href="{r["url"]}" target="_blank" rel="noopener">{r["repo"]}</a>'
            f' <span class="text-muted small">· pushed {r["pushed_days"]}d ago · {r["curators"]} curators</span></li>'
            for r in buckets["reminders"]) or '<li class="text-muted small">Nothing moving here.</li>'
        body = f'''<div class="page">
  <p class="text-muted small mb-1"><a href="/bloggista/links/">← links</a> · <a href="{BASE}/">all shelves</a></p>
  <h1 class="page-title">{name}</h1>
  <p class="text-muted">Candidates for this shelf, ranked by topical fit x curator overlap.
  Routing is fuzzy on purpose — the list is a hint, not a label.</p>

  <h2 class="mt-4">New to you</h2>
  <div class="blog-grid row">
{new_cards}
  </div>

  <h2 class="mt-5">Already on this shelf, but moving</h2>
  <ul class="list-unstyled">{rem_rows}</ul>
</div>'''
        page(os.path.join(BLOG, "picks", f"{slug(name)}.html"), name, body, date_iso,
             permalink=f"/picks/{slug(name)}/")

    uncat = d.get("uncategorized") or []
    if uncat:
        uc_cards = "\n".join(
            card(u, extra=f" · suggest: {u['suggested']}" if u.get("confident") else " · no clear shelf")
            for u in uncat)
        uc_body = f'''<div class="page">
  <p class="text-muted small mb-1"><a href="/bloggista/links/">← links</a> · <a href="{BASE}/">all shelves</a></p>
  <h1 class="page-title">Uncategorized</h1>
  <p class="text-muted">{d.get("uncategorized_count", len(uncat))} repos you starred but never sorted.
  Sorted by stars here; the label under each card is the shelf the profile router thinks it belongs on —
  a suggestion, not a fact. Where it says "no clear shelf", the repo is genuinely between shelves.</p>
  <div class="blog-grid row">
{uc_cards}
  </div>
</div>'''
        page(os.path.join(BLOG, "picks", "uncategorized.html"), "Uncategorized", uc_body, date_iso,
             permalink="/picks/uncategorized/")
        by_list["Uncategorized"] = {"new": [], "reminders": [], "count": d.get("uncategorized_count", len(uncat))}

    rows = "\n".join(
        f'''  <div class="col-12 col-md-6 mb-3">
    <a href="{BASE}/{slug(name)}/" class="blog-card d-block text-decoration-none p-3">
      <h3 class="blog-card-title mb-1">{name}</h3>
      <p class="text-muted small mb-0">{(d.get("lists") or {}).get(name, b.get("count", 0))} on the shelf · {len(b["new"])} new · {len(b["reminders"])} moving</p>
    </a>
  </div>''' for name, b in sorted(by_list.items(), key=lambda kv: -len(kv[1]["new"])))

    idx = f'''<div class="page">
  <p class="text-muted small mb-1"><a href="/bloggista/links/">← links</a></p>
  <h1 class="page-title">Picks by shelf</h1>
  <p class="text-muted">The same trending run, routed to the lists it belongs on.
  Ranked by topical fit x curator overlap, with an ambiguity penalty so a repo that fits
  every shelf fits none. Run: {run}.</p>
  <div class="row">
{rows}
  </div>
</div>'''
    page(os.path.join(BLOG, "picks", "index.html"), "Picks by shelf", idx, date_iso)
    print(f"wrote picks/index.html + {len(by_list)} shelf pages")


if __name__ == "__main__":
    main()

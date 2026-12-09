#!/usr/bin/env python3
"""Publish a day's curator ranking as dated batch pages on the blog.

    python3 scripts/trends_pages.py --json /opt/data/projects/bloggista/_data/trending.json \
        --label Trends_5_Dec_26 --date 2026-12-05 --batch 12

Writes, under the blog root:
    trends/index.html                      <- every dated folder, newest first
    trends/<label>/index.html              <- the batches of that day, in order
    trends/<label>/batch-01.html ...       <- 12 repos each, as thumbnail cards

Pages are plain site pages (not a collection) so the URL path mirrors the folder
the owner asked for.
"""
import argparse
import json

from sitecfg import fix
import os
import re
from datetime import datetime

BLOG = "/opt/data/projects/bloggista"


def label_to_date(label):
    """Trends_5_Dec_26 -> '5 Dec 2026' (raw label if it does not parse)."""
    m = re.match(r"Trends_(\d{1,2})_([A-Za-z]{3})_(\d{2})", label)
    if not m:
        return label.replace("Trends_", "").replace("_", " ")
    suffix = label[m.end():].strip("-").strip()
    base = f"{int(m.group(1))} {m.group(2).title()} 20{m.group(3)}"
    return f"{base} · {suffix}" if suffix else base


_MONTH_ORDER = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def label_key(label):
    """Chronological sort key. String order is wrong: Trends_10_Dec_26 sorts before
    Trends_8_Dec_26 because '1' < '8'. Parse the date instead."""
    m = re.match(r"Trends_(\d{1,2})_([A-Za-z]{3})_(\d{2})", label)
    if not m:
        return (0, 0, 0)
    day, mon, yy = int(m.group(1)), m.group(2).title(), int(m.group(3))
    return (yy, _MONTH_ORDER.get(mon, 0), day)


BATCH_INTRO = [
    "The top of the run: repos several curators starred inside the same window. This is the strongest signal the pipeline produces.",
    "Still high overlap, now into territory where the lists disagree — agents, self-hosting and design tooling mixed.",
    "Where the runner-up tier starts. These are starred by two curators, which is one independent agreement rather than a trend.",
    "Second-tier overlap. Worth reading the description before clicking: the names get less self-explanatory here.",
    "The long middle. Single-curator stars, kept because the repo itself is notable rather than because of the overlap.",
    "Continues the single-curator band. Treat these as an index, not a recommendation.",
    "Lower half of the ranking. Skim for a name you recognise and ignore the rest.",
    "Mostly established projects that earned a star rather than a burst.",
    "The tail: one curator each, ranked by GitHub stars. Discovery value is low, completeness value is high.",
]


def slug_ok(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def card(t):
    desc = (t.get("desc") or "").replace("|", "/").strip()
    return f'''    <div class="col-12 col-sm-6 col-md-4 col-lg-3 mb-4">
      <a href="{t['url']}" target="_blank" rel="noopener" class="blog-card text-decoration-none">
        <div class="blog-card-image">
          <img src="{t['thumb']}" alt="{t['repo']} repository preview" loading="lazy"
               onerror="this.src='/bloggista/assets/images/portfolio-placeholder.svg'"/>
        </div>
        <div class="blog-card-content">
          <h3 class="blog-card-title">{t['repo']}</h3>
          <p class="blog-card-date">{t['curators']} curators · {t['stars']:,}★</p>
          <p class="blog-card-excerpt">{desc[:150]}</p>
        </div>
      </a>
    </div>'''


def write_page(path, title, body_html, date_iso, permalink=None):
    fm = f'''---
layout: default
title: "{title}"
date: {date_iso}
'''
    if permalink:
        fm += f"permalink: {permalink}\n"
    fm += "---\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(fix(fm) + fix(body_html))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(BLOG, "_data", "trending.json"))
    ap.add_argument("--label", required=True, help="folder name, e.g. Trends_5_Dec_26")
    ap.add_argument("--date", required=True, help="ISO date of the run")
    ap.add_argument("--batch", type=int, default=12)
    a = ap.parse_args()

    data = json.load(open(a.json))
    items = data["items"]
    label = a.label
    pretty = label_to_date(label)
    out_dir = os.path.join(BLOG, "trends", label)
    os.makedirs(out_dir, exist_ok=True)

    batches = [items[i:i + a.batch] for i in range(0, len(items), a.batch)]
    links = []
    for n, chunk in enumerate(batches, 1):
        first = (n - 1) * a.batch + 1
        last = first + len(chunk) - 1
        title = f"{pretty} — batch {n:02d} (ranks {first}–{last})"
        intro = BATCH_INTRO[min(n - 1, len(BATCH_INTRO) - 1)]
        body = f'''<div class="page">
  <p class="text-muted small mb-1"><a href="/bloggista/links/">← links</a> · <a href="/bloggista/trends/">all runs</a> · <a href="/bloggista/trends/{label}/">{pretty}</a> · <a href="/bloggista/picks/">picks by shelf →</a></p>
  <h1 class="page-title">{pretty} — batch {n:02d}</h1>
  <p class="text-muted">Ranks {first}–{last} of {len(items)} · curator overlap · {a.date}. {intro}</p>
  <div class="blog-grid row">
{chr(10).join(card(t) for t in chunk)}
  </div>
  <p class="small mt-3">'''
        if n > 1:
            body += f'<a href="/bloggista/trends/{label}/batch-{n-1:02d}/">← batch {n-1:02d}</a> · '
        if n < len(batches):
            body += f'<a href="/bloggista/trends/{label}/batch-{n+1:02d}/">batch {n+1:02d} →</a>'
        body += "</p></div>"
        write_page(os.path.join(out_dir, f"batch-{n:02d}.html"), title, body, a.date,
                   permalink=f"/trends/{label}/batch-{n:02d}/")
        links.append((n, first, last, len(chunk), title))
        print(f"  batch-{n:02d}.html  ranks {first}-{last}")

    # day index: every repository on one page, grouped by batch
    jumps = " · ".join(f'<a href="#batch-{n:02d}">{n:02d}</a>' for n in range(1, len(batches) + 1))
    blocks = []
    for n, chunk in enumerate(batches, 1):
        first = (n - 1) * a.batch + 1
        last = first + len(chunk) - 1
        blocks.append(f'''  <h2 class="mt-5" id="batch-{n:02d}">Batch {n:02d} — ranks {first}–{last}
    <a class="small" href="/bloggista/trends/{label}/batch-{n:02d}/">open page →</a></h2>
  <div class="blog-grid row">
{chr(10).join(card(t) for t in chunk)}
  </div>''')
    day_body = f'''<div class="page">
  <p class="text-muted small mb-1"><a href="/bloggista/links/">← links</a> · <a href="/bloggista/trends/">all runs</a> · <a href="/bloggista/picks/">picks by shelf →</a></p>
  <h1 class="page-title">{pretty}</h1>
  <p class="text-muted">{len(items)} repositories ranked by curator overlap, {len(batches)} batches of {a.batch}.
  Thumbnails are the repositories themselves. Jump to a batch: {jumps}</p>
{chr(10).join(blocks)}
</div>'''
    write_page(os.path.join(out_dir, "index.html"), pretty, day_body, a.date)

    # all-runs index
    days = sorted([d for d in os.listdir(os.path.join(BLOG, "trends"))
                   if os.path.isdir(os.path.join(BLOG, "trends", d))],
                  key=label_key, reverse=True)
    day_cards = "\n".join(
        f'''  <div class="col-12 col-md-6 mb-4">
    <a href="/bloggista/trends/{d}/" class="blog-card d-block text-decoration-none p-3">
      <h3 class="blog-card-title mb-1">{label_to_date(d)}</h3>
      <p class="text-muted small mb-1">{len(items) if d == label else 100} repos · curator-overlap run</p>
      <p class="small mb-0">Open the run — every repository, batched twelve at a time</p>
    </a>
  </div>''' for d in days)
    idx_body = f'''<div class="page">
  <h1 class="page-title">Trending runs</h1>
  <p class="text-muted">Each day the curator pipeline runs, its ranking lands here — newest first,
  batched, every repository with its own thumbnail.</p>
  <div class="row">
{day_cards}
  </div>
</div>'''
    write_page(os.path.join(BLOG, "trends", "index.html"), "Trending runs", idx_body, a.date)

    # machine-readable run list so /links/ can lead with the dated folders
    runs = []
    for d in days:
        p_day = os.path.join(BLOG, "trends", d, "index.html")
        n_repos, n_batches = 0, 0
        if os.path.exists(p_day):
            txt = open(p_day, encoding="utf-8").read()
            m = re.search(r"(\d+) repositories ranked by curator overlap, (\d+) batches", txt)
            if m:
                n_repos, n_batches = int(m.group(1)), int(m.group(2))
        runs.append({"label": d, "pretty": label_to_date(d), "repos": n_repos, "batches": n_batches})
    json.dump(runs, open(os.path.join(BLOG, "_data", "runs.json"), "w"), indent=1)
    print(f"wrote {out_dir} ({len(batches)} batches) and the two indexes")


if __name__ == "__main__":
    main()

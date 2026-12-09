#!/usr/bin/env python3
"""Render the demand runs: what people asked for, what exists, what is missing.

    python3 scripts/demand_pages.py [--label Demand_9_Dec_26]

Writes:
    signal/gaps/index.html            <- every dated run, newest first
    signal/gaps/<label>/index.html    <- one day's needs, ranked by opportunity
"""
from __future__ import annotations

import argparse
import json
import os
import re

from sitecfg import fix

BLOG = "/opt/data/projects/bloggista"
DATA = os.path.join(BLOG, "_data", "demand.json")

_MONTH = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def label_to_date(label: str) -> str:
    m = re.match(r"Demand_(\d{1,2})_([A-Za-z]{3})_(\d{2})", label)
    return f"{int(m.group(1))} {m.group(2).title()} 20{m.group(3)}" if m else label


def label_key(label: str):
    m = re.match(r"Demand_(\d{1,2})_([A-Za-z]{3})_(\d{2})", label)
    return (int(m.group(3)), _MONTH.get(m.group(2).title(), 0), int(m.group(1))) if m else (0, 0, 0)


def esc(t: str) -> str:
    return (t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def write_page(path: str, title: str, body: str, date_iso: str, permalink: str | None = None):
    fm = f'---\nlayout: default\ntitle: "{title}"\ndate: {date_iso}\n'
    if permalink:
        fm += f"permalink: {permalink}\n"
    fm += "---\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(fix(fm) + fix(body))


def gap_block(gap: dict) -> str:
    total = gap.get("total")
    if total is None:
        return '<div class="small text-muted">Not gap-checked — daily runs only collect; the pattern comes from reading them.</div>'
    if total == 0:
        verdict = '<strong style="color:#198754">Nothing on GitHub matches this.</strong>'
    elif total < 10:
        verdict = f'<strong style="color:#b58100">Only {total} repos match — thin coverage.</strong>'
    else:
        verdict = f'<span class="text-muted">{total:,} repos already match — probably solved.</span>'
    top = "".join(
        f'<li><a href="https://github.com/{esc(t["name"])}" target="_blank" rel="noopener">{esc(t["name"])}</a>'
        f' <span class="text-muted small">{t.get("stars", 0):,}★ — {esc(t.get("desc") or "")}</span></li>'
        for t in (gap.get("top") or []))
    return f'{verdict}<ul class="small mt-1 mb-0">{top}</ul>' if top else verdict


def item_card(it: dict) -> str:
    phrases = " ".join(
        f'<span class="badge rounded-pill" style="background:#1f2a44;border:1px solid #33415c;color:#c9d4e8">{esc(p)}</span>'
        for p in it.get("phrases") or [])
    stars = it.get("stars_match") or []
    trend = it.get("trend_match") or []
    extra = ""
    if stars:
        extra += "<div class='small mt-2'><strong>Already in your stars:</strong> " + ", ".join(
            f'<a href="{esc(s.get("url") or "#")}" target="_blank" rel="noopener">{esc(s["name"])}</a>'
            f' <span class="text-muted">({s.get("stars") or 0:,}★)</span>' for s in stars) + "</div>"
    if trend:
        extra += "<div class='small mt-1'><strong>Also moving in trending:</strong> " + ", ".join(
            esc(t["name"]) for t in trend) + "</div>"
    return f'''
  <div class="blog-card mb-3">
    <div class="small text-muted mb-1">{esc(it.get("sub") or "")} · {it.get("likes", 0):,}▲ ·
      {it.get("comments", 0):,} comments · opportunity {it.get("opportunity") or it.get("score")}</div>
    <h3 class="blog-card-title mb-2"><a href="{esc(it.get("url") or "#")}" target="_blank" rel="noopener">{esc(it.get("title"))}</a></h3>
    <div class="mb-2">{phrases}</div>
    <div class="small"><strong>What exists today:</strong>{gap_block(it.get("gap") or {})}</div>
    {extra}
  </div>'''


def run_page(run: dict) -> str:
    items = run.get("items") or []
    hot = [i for i in items if (i.get("opportunity") or i.get("score") or 0) >= 9]
    rest = [i for i in items if i not in hot]
    body = f'''<div class="page">
  <p class="text-muted small mb-1"><a href="/signal/gaps/">← all demand runs</a> · <a href="/signal/">signal</a></p>
  <h1 class="page-title">{label_to_date(run.get("label", ""))}</h1>
  <p class="text-muted">{len(items)} posts where someone asked for a tool or admitted a manual workaround,
  from {esc(', '.join('r/' + s for s in run.get('subs') or []))}.
  Read them daily — the pattern is the same need showing up again next week, not a score today.
  The repo list underneath is the other half: a need here and a repo there that answers it is worth a look.</p>
  <h2 class="mt-4">Worth a look <span class="small text-muted">{len(hot)}</span></h2>
  {''.join(item_card(i) for i in hot) or '<p class="text-muted">Nothing scored high today.</p>'}
  <h2 class="mt-5">Also asked <span class="small text-muted">{len(rest)}</span></h2>
  {''.join(item_card(i) for i in rest)}
  <h2 class="mt-5">Repos today <span class="small text-muted">{len(run.get("repos") or [])}</span></h2>
  <p class="small text-muted">Rising first, then the day's most-starred-by-curators. Same list twice is the signal:
  a need in the asks above and a repo in this list that answers it.</p>
  <ul class="ps-0">
  {''.join(f'<li class="mb-2" style="list-style:none"><a href="https://github.com/{esc(r["name"] or "")}" target="_blank" rel="noopener">{esc(r["name"] or "")}</a>'
           f' <span class="text-muted small">{esc(r.get("signal") or "")} · {r.get("curators") or 0} curators — {esc((r.get("desc") or "")[:90])}</span></li>'
           for r in (run.get("repos") or []))}
  </ul>
</div>'''
    return body


def index_page(runs: dict) -> str:
    cards = []
    for label in sorted(runs, key=label_key, reverse=True):
        run = runs[label]
        items = run.get("items") or []
        best = max((i.get("opportunity") or 0 for i in items), default=0)
        thin = sum(1 for i in items if (i.get("gap") or {}).get("total") is not None and (i.get("gap") or {}).get("total", 99) < 10)
        cards.append(f'''
  <div class="blog-card mb-3">
    <h3 class="blog-card-title mb-1"><a href="/signal/gaps/{esc(label)}/">{label_to_date(label)}</a></h3>
    <div class="text-muted small">{len(items)} needs · {thin} with thin coverage · top score {best}</div>
  </div>''')
    return f'''<div class="page">
  <h1 class="page-title">Gaps</h1>
  <p class="text-muted">What people asked for online, checked against what already exists.
  A need that recurs and has no good tool behind it is the only honest reason to build something.</p>
  {''.join(cards)}
</div>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    a = ap.parse_args()

    data = json.load(open(DATA))
    runs = data.get("runs") or {}
    if not runs:
        raise SystemExit("no runs in _data/demand.json")

    for label in ([a.label] if a.label else list(runs)):
        run = runs[label]
        out = os.path.join(BLOG, "signal", "gaps", label, "index.html")
        write_page(out, label_to_date(label), run_page({**run, "label": label}),
                   run.get("date", "2026-12-09"), permalink=f"/signal/gaps/{label}/")
        print(f"wrote {out}")

    write_page(os.path.join(BLOG, "signal", "gaps", "index.html"), "Gaps",
               index_page(runs), "2026-12-09", permalink="/signal/gaps/")
    print(f"wrote {os.path.join(BLOG, 'signal', 'gaps', 'index.html')} ({len(runs)} runs)")


if __name__ == "__main__":
    main()

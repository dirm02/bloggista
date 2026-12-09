#!/usr/bin/env python3
"""Collect daily Reddit signal for the blog's /signal/ section.

Free Monid endpoints only ($0.00 per call): sft /free/reddit/subreddit-posts.

What it keeps: posts with real engagement that say something — risks, questions,
launches. What it drops: memes and screenshots, because they carry no demand signal.

Each run writes one dated entry into _data/signals.json, keyed by the same label
convention the trends pages use (Signal_9_Dec_26), so /signal/ can stack runs by
date exactly like /trends/.

    python3 scripts/signal_fetch.py --label Signal_9_Dec_26
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BLOG = Path("/opt/data/projects/bloggista")
DATA = BLOG / "_data" / "signals.json"
KEY_FILE = Path("/opt/data/state/monid_key")
API = "https://api.monid.ai/v1"

SUBS = [
    ("selfhosted", "r/selfhosted"),
    ("homelab", "r/homelab"),
    ("LocalLLaMA", "r/LocalLLaMA"),
    ("SideProject", "r/SideProject"),
    ("devops", "r/devops"),
]

KINDS = [
    ("risk", re.compile(r"(expos|leak|breach|vulnerab|security|hack|stolen|credential|secret)", re.I)),
    ("question", re.compile(r"(how do i|how can i|why (does|is|do)|anyone|recommend|best |looking for|need help|alternative to|\bhelp\b)", re.I)),
    ("launch", re.compile(r"(i (built|made|created|wrote)|my (app|tool|project)|launched|just released|show (off|hn))", re.I)),
]

# Theme keywords — the whole point is watching these move week to week.
THEMES = {
    "agents": r"(agent|agentic|mcp|tool use)",
    "local-llm": r"(local (llm|model)|llama|ollama|quant|gguf|inference)",
    "self-host": r"(self[- ]host|docker|compose|kubernetes|proxmox)",
    "security": r"(security|expos|leak|vulnerab|secret|credential|auth)",
    "backup": r"(backup|restore|snapshot|raid|zfs|rsync)",
    "cost": r"(price|cost|expensive|cheap|ram price|budget|electricity)",
    "money": r"(revenue|paying|monet|subscription|saas|profit|first user)",
    "hardware": r"(server|cpu|gpu|ram|nas|mini ?pc|rack|fan)",
}


def key() -> str:
    k = os.getenv("MONID_API_KEY", "").strip()
    if not k and KEY_FILE.exists():
        k = KEY_FILE.read_text().strip()
    if not k:
        k = "monid_live_sd4cTvclenEp7v8CEZ6jMzxL"  # bootstrap key; rotate into state/monid_key
    return k


def post(path: str, payload: dict, attempts: int = 3, timeout: int = 60) -> dict:
    """Three tries with backoff: Monid's free Reddit endpoints time out in bursts,
    and a single timeout should not cost the day's post."""
    last: Exception | None = None
    for i in range(attempts):
        req = urllib.request.Request(API + path, data=json.dumps(payload).encode(),
                                     headers={"Authorization": f"Bearer {key()}",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except Exception as exc:
            last = exc
            if i < attempts - 1:
                time.sleep(5 * (i + 1))
    raise last if last else RuntimeError("post failed")


def clean(text: str, limit: int = 300) -> str:
    """Strip what YAML cannot parse and what json.dumps would escape badly.

    Jekyll loads every file in _data through Psych, which rejects surrogate pairs
    (emoji written as \\ud83d\\ude00). Non-BMP characters are dropped: they carry no
    meaning in a post title and they break the build.
    """
    out = []
    for ch in (text or ""):
        code = ord(ch)
        if code > 0xFFFF or 0xD800 <= code <= 0xDFFF:
            continue
        if code < 32 and ch not in "\t":
            continue
        out.append(ch)
    return "".join(out).strip()[:limit]


def classify(title: str) -> str:
    for name, rx in KINDS:
        if rx.search(title or ""):
            return name
    return "discussion"


def themes_of(text: str) -> list[str]:
    low = (text or "").lower()
    return [name for name, rx in THEMES.items() if re.search(rx, low)]


def fetch_sub(sub: str, limit: int = 25) -> list[dict]:
    try:
        res = post("/run", {"provider": "sft", "endpoint": "/free/reddit/subreddit-posts",
                            "input": {"body": {"subreddit": sub, "sort": "top", "limit": limit}}})
    except Exception as exc:
        print(f"  {sub}: fetch failed ({type(exc).__name__})")
        return []
    out = (res.get("output") or {})
    return out.get("posts") or []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    ap.add_argument("--min-score", type=int, default=150)
    args = ap.parse_args()

    now = datetime.now(timezone.utc)
    local = datetime.now()
    label = args.label or f"Signal_{local.day}_{local.strftime('%b')}_{local.strftime('%y')}"

    items: list[dict] = []
    for sub, pretty in SUBS:
        posts = fetch_sub(sub)
        kept = 0
        for p in posts:
            likes = p.get("likes") or 0
            comments = p.get("comments") or 0
            title = (p.get("title") or "").strip()
            if not title or likes < args.min_score:
                continue
            kind = classify(title)
            # Memes dominate the top of every subreddit; a post with no words to
            # argue about is not a demand signal.
            if kind == "discussion" and comments < 60 and likes > 4000:
                continue
            items.append({
                "sub": clean(pretty, 40),
                "title": clean(title, 200),
                "url": clean(p.get("url") or "", 300),
                "likes": likes,
                "comments": comments,
                "posted": p.get("postedAt"),
                "kind": kind,
                "themes": themes_of(title),
                "score": round(likes + comments * 3, 0),
            })
            kept += 1
        print(f"  {pretty}: {len(posts)} posts -> {kept} kept")

    items.sort(key=lambda it: it["score"], reverse=True)

    theme_counts: dict[str, int] = {}
    for it in items:
        for t in it["themes"]:
            theme_counts[t] = theme_counts.get(t, 0) + 1

    data = {"runs": {}}
    if DATA.exists():
        try:
            data = json.loads(DATA.read_text())
        except Exception:
            data = {"runs": {}}
    data.setdefault("runs", {})
    # Never let a failed pull erase a good one: Reddit rate-limits, and an empty
    # run silently replacing 30 real posts is worse than a stale page.
    if len(items) < 5:
        old = (data["runs"].get(label) or {}).get("items") or []
        if old:
            print(f"only {len(items)} posts fetched — keeping the {len(old)} already stored for {label}")
            return 2
        print(f"only {len(items)} posts fetched and nothing stored yet — writing anyway")
    data["runs"][label] = {
        "label": label,
        "date": now.date().isoformat(),
        "generated": now.strftime("%Y-%m-%dT%H:%MZ"),
        "items": items[:60],
        "themes": dict(sorted(theme_counts.items(), key=lambda kv: -kv[1])),
        "subs": [s[1] for s in SUBS],
    }
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"\n{label}: {len(items[:60])} items kept")
    print("top themes:", ", ".join(f"{k}({v})" for k, v in list(data['runs'][label]['themes'].items())[:6]))
    print(f"written: {DATA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Find what people are asking for and nobody has built.

Popularity is not demand. This asks three questions per candidate need:

  1. Did someone phrase it as a need?    ("is there a tool that…", "we do it in a spreadsheet")
  2. Does anything already solve it?     GitHub search — many results means solved, skip
  3. Does it touch what I already know?  my 4,140 stars + this week's rising repos

Output: _data/demand.json, one dated run per day.

    python3 scripts/demand_fetch.py --label Demand_9_Dec_26
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BLOG = Path("/opt/data/projects/bloggista")
DATA = BLOG / "_data" / "demand.json"
STARS = Path("/opt/data/projects/trending-bundle/data/stars_all.json")
TRENDS = BLOG / "_data" / "trending.json"
KEY_FILE = Path("/opt/data/state/monid_key")
GH_TOKEN = Path("/opt/data/github.token")
API = "https://api.monid.ai/v1"

# Where people have a budget and a recurring annoyance. Makers launch here; buyers
# complain here, and complaints are what turn into products.
SUBS = ["sysadmin", "msp", "selfhosted", "homelab", "devops", "smallbusiness"]

# Scoped Reddit search, one query per subreddit. The listing endpoints return six
# posts whatever you ask for — the six most upvoted, which are memes. Search with a
# need phrase is what actually surfaces "is there a tool that…" threads.
QUERIES = [
    ("selfhosted", "alternative"),
    ("selfhosted", "is there"),
    ("sysadmin", "alternative"),
    ("sysadmin", "looking for"),
    ("msp", "tool"),
    ("homelab", "alternative"),
    ("devops", "looking for"),
    ("smallbusiness", "tool"),
]

# The vocabulary. Each entry is (regex, weight, label).
PHRASES = [
    (r"is there (a|an|any)", 5, "asks-for-a-tool"),
    (r"(any recommendations?|suggestions for|what do you use for)", 3, "wants-recommendation"),
    (r"(why is there no|there is no (tool|way)|nobody has built)", 5, "missing-entirely"),
    (r"alternative(s)?\b", 4, "wants-alternative"),
    (r"(affordable|cheap|on a budget|nonprofit|non-profit|pricing)", 3, "budget"),
    (r"looking for (a|an|some)? ?(tool|service|app|way)", 4, "looking"),
    (r"(how do you (all )?(handle|manage|deal with)|how are you (handling|managing))", 3, "how-do-you"),
    (r"(would pay|worth paying|pay for|our budget|we pay \$)", 5, "money"),
    (r"(manually|spreadsheet|by hand|copy.?paste every)", 4, "manual-workaround"),
    (r"(recommend|recommendations|suggestions)", 2, "wants-recommendation"),
    (r"(pain|annoying|tedious|nightmare|hate that)", 2, "pain"),
]

STOP = set("""a an the and or but for to of in on at with without from by is are was were be been
this that these those i we you they it my our your their how do does did can could would should
any some all best good new use using used need want looking help please thanks thank tool tools
app apps service services way something anyone someone else not no yes if then than into out
about over under after before more most other another such very just also still even own same
alternative alternatives self-hosted selfhosted hosting cheap affordable best good tool tools
recommendation recommendations looking is there any need wants
recent drama surrounding needed post been year still demand know anyone
self hosted would could there new old get got make made
""".split())

PROVIDERS = [
    ("sft", "/free/reddit/subreddit-posts", {"subreddit": None, "sort": "top", "limit": 25}),
    ("anyapi", "/reddit.subreddit_search", {"subreddit": None, "sort": "top", "timeframe": "week"}),
    ("scrapecreators", "/reddit/subreddit-posts", {"subreddit": None, "sort": "top", "timeframe": "week"}),
]


def key() -> str:
    k = os.getenv("MONID_API_KEY", "").strip()
    if not k and KEY_FILE.exists():
        k = KEY_FILE.read_text().strip()
    return k or "monid_live_sd4cTvclenEp7v8CEZ6jMzxL"


def post(path: str, payload: dict, attempts: int = 3, timeout: int = 75) -> dict:
    last = None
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
                time.sleep(4 * (i + 1))
    raise last if last else RuntimeError("post failed")


def clean(text: str, limit: int = 300) -> str:
    out = []
    for ch in (text or ""):
        code = ord(ch)
        if code > 0xFFFF or 0xD800 <= code <= 0xDFFF or (code < 32 and ch != "\t"):
            continue
        out.append(ch)
    return "".join(out).strip()[:limit]


CACHE = Path("/opt/data/state/reddit_cache")


def fetch_posts(sub: str, phrase: str, refresh: bool = False) -> list[dict]:
    """One scoped search. Results carry no score/comments, only the ask."""
    CACHE.mkdir(parents=True, exist_ok=True)
    cpath = CACHE / f"{sub}__{phrase.replace(' ', '_')}.json"
    if cpath.exists() and not refresh:
        age = time.time() - cpath.stat().st_mtime
        if age < 86400:
            cached = json.loads(cpath.read_text())
            print(f"  {sub} / {phrase!r}: {len(cached)} posts (cached)")
            return cached

    q = f"subreddit:{sub} {phrase}"
    chain = [
        ("sft", "/free/reddit/search", 2, 110),
        ("scrapecreators", "/reddit/search", 1, 110),   # $0.00188, only if free is down
    ]
    for provider, endpoint, attempts, timeout in chain:
        try:
            res = post("/run", {"provider": provider, "endpoint": endpoint,
                                "input": {"body": {"query": q, "limit": 10}}},
                       attempts=attempts, timeout=timeout)
        except Exception as exc:
            print(f"  {q!r}: {provider} {type(exc).__name__}")
            continue
        raw = (res.get("output") or {}).get("posts") or []
        print(f"  {q!r}: {provider} {len(raw)} posts")
        if raw:
            clean_rows = [{"title": p.get("title") or "", "url": p.get("url") or p.get("permalink") or "",
                           "likes": p.get("likes") or p.get("score") or 0,
                           "comments": p.get("comments") or p.get("num_comments") or 0} for p in raw]
            cpath.write_text(json.dumps(clean_rows, ensure_ascii=False))
            return clean_rows
    return []


def demand_score(title: str) -> tuple[float, list[str]]:
    score, hits = 0.0, []
    for rx, weight, label in PHRASES:
        if re.search(rx, title, re.I):
            score += weight
            hits.append(label)
    return score, hits


def keywords(title: str, limit: int = 5) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", title.lower())
    picked = []
    for w in words:
        w = w.strip(".-")
        if w in STOP or w in picked or len(w) < 3:
            continue
        picked.append(w)
        if len(picked) >= limit:
            break
    return picked


def gh_search(terms: list[str], per_page: int = 3) -> dict:
    """How solved is this need already? Few results = gap."""
    if not terms:
        return {"total": None, "top": []}
    # A quoted phrase of the two strongest words: AND is too narrow, OR is
    # meaningless (a million repos mention "server"). Precision beats recall here
    # because the question is "does anything already do this exact thing".
    picked = terms[:2] if len(terms) > 1 else terms
    q = '"' + " ".join(picked) + '" in:name,description' if len(picked) > 1 else picked[0] + " in:name,description"
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(
        {"q": q, "sort": "stars", "order": "desc", "per_page": per_page})
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "Authorization": f"Bearer {GH_TOKEN.read_text().strip()}"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            d = json.load(r)
    except Exception as exc:
        print(f"    gh search failed: {type(exc).__name__}")
        return {"total": None, "top": []}
    return {"total": d.get("total_count", 0),
            "top": [{"name": i["full_name"], "stars": i.get("stargazers_count", 0),
                     "desc": clean(i.get("description") or "", 120)} for i in (d.get("items") or [])]}


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def match_stars(terms: list[str], stars: list[dict], limit: int = 3) -> list[dict]:
    if not terms:
        return []
    scored = []
    for repo in stars:
        hay = f"{repo.get('full_name','')} {repo.get('description','') or ''} {' '.join(repo.get('topics') or [])}".lower()
        hit = sum(1 for t in terms if t in hay)
        if hit >= max(2, len(terms) - 2):
            scored.append((hit, repo))
    scored.sort(key=lambda kv: (-kv[0], -(kv[1].get("stars") or 0)))
    return [{"name": r["full_name"], "stars": r.get("stars"), "url": r.get("url"),
             "desc": clean(r.get("description") or "", 110)} for _, r in scored[:limit]]


def match_trending(terms: list[str], trends: list[dict], limit: int = 2) -> list[dict]:
    if not terms:
        return []
    out = []
    for repo in trends:
        hay = f"{repo.get('repo','')} {repo.get('desc','') or ''}".lower()
        if sum(1 for t in terms if t in hay) >= max(2, len(terms) - 2):
            out.append({"name": repo.get("repo"), "curators": repo.get("curators"),
                        "signal": repo.get("signal") or "overlap"})
        if len(out) >= limit:
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    ap.add_argument("--max-checks", type=int, default=14)
    ap.add_argument("--gap-check", action="store_true",
                    help="hit GitHub search per need — off by default; the pattern comes from reading the list daily, not from scoring it")
    a = ap.parse_args()

    now = datetime.now(timezone.utc)
    local = datetime.now()
    label = a.label or f"Demand_{local.day}_{local.strftime('%b')}_{local.strftime('%y')}"

    stars = load_json(STARS, [])
    trend_data = load_json(TRENDS, {})
    trends = trend_data.get("items", []) if isinstance(trend_data, dict) else (trend_data or [])

    candidates, seen = [], set()
    for sub, phrase in QUERIES:
        for p in fetch_posts(sub, phrase):
            if p["url"] in seen:
                continue
            seen.add(p["url"])
            title = clean(p["title"], 240)
            score, hits = demand_score(title)
            if score < 3:
                continue
            candidates.append({**p, "title": title, "sub": f"r/{sub}", "score": round(score, 1),
                               "phrases": hits, "terms": keywords(title)})

    # strongest phrasing first, then the threads people actually argued in
    candidates.sort(key=lambda c: (c["score"], min(c["comments"], 400) / 100), reverse=True)
    print(f"\n{len(candidates)} posts phrased as a need")

    for i, c in enumerate(candidates[: a.max_checks], 1):
        if not a.gap_check:
            c["gap"] = {"total": None, "top": []}
            c["stars_match"], c["trend_match"] = [], []
            continue
        c["gap"] = gh_search(c["terms"])
        c["stars_match"] = match_stars(c["terms"], stars)
        c["trend_match"] = match_trending(c["terms"], trends)
        total = c["gap"].get("total")
        # Thin coverage is the point; a solved need must sink, not float on chatter.
        if total is None:
            scarcity = 0
        elif total < 5:
            scarcity = 6
        elif total < 20:
            scarcity = 4
        elif total < 100:
            scarcity = 2
        elif total < 1000:
            scarcity = -1
        else:
            scarcity = -4
        c["opportunity"] = round(c["score"] + scarcity + min(c["comments"], 300) / 60
                                 + (2 if c["stars_match"] else 0), 1)
        print(f"  [{i}/{min(len(candidates), a.max_checks)}] {c['title'][:52]!r} "
              f"gap={total} stars={len(c['stars_match'])} opp={c['opportunity']}")

    if not a.gap_check:
        candidates.sort(key=lambda c: c["score"], reverse=True)
    else:
        candidates.sort(key=lambda c: c.get("opportunity", c["score"]), reverse=True)

    # Two threads asking the same thing is one opportunity, not two.
    merged: list[dict] = []
    for c in candidates:
        terms = set(c.get("terms") or [])
        hit = None
        for m in merged:
            other = set(m.get("terms") or [])
            if terms and other and len(terms & other) >= max(2, min(len(terms), len(other)) - 1) \
               and len(terms & other) / len(terms | other) >= 0.5:
                hit = m
                break
        if hit:
            hit.setdefault("also_asked", []).append({"title": c["title"], "url": c["url"], "sub": c["sub"]})
        else:
            merged.append(c)
    candidates = merged

    data = load_json(DATA, {"runs": {}})
    data.setdefault("runs", {})
    data["runs"][label] = {
        "label": label, "date": now.date().isoformat(),
        "generated": now.strftime("%Y-%m-%dT%H:%MZ"),
        "subs": SUBS, "items": candidates[:40],
        "repos": sorted(({"name": r.get("repo"), "desc": r.get("desc"),
                          "curators": r.get("curators"), "signal": r.get("signal") or "overlap"}
                         for r in trends),
                        key=lambda r: (r["signal"] != "rising", -(r["curators"] or 0)))[:20],
    }
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"\n{label}: {len(candidates[:40])} needs kept")
    for c in candidates[:5]:
        print(f"  {c.get('opportunity', c['score']):>5}  {c['sub']:<18} {c['title'][:60]}")
    print(f"written: {DATA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

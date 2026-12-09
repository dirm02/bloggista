#!/usr/bin/env python3
"""Export the newest curator run to _data/trending.json for the blog.

Jekyll parses _data/*.json through Psych, which rejects the surrogate-pair escapes
that emoji in repo descriptions produce ("invalid Unicode character escape"), so
everything here is ASCII-sanitised on the way out.

    python3 scripts/export_trending.py                 # newest run by mtime
    python3 scripts/export_trending.py --run-dir <path>
"""
import argparse
import glob
import json
import os
import re

BLOG = "/opt/data/projects/bloggista"
RUNS = "/opt/data/projects/trending-bundle/Trending_projects"


def ascii_safe(s, n=200):
    s = s or ""
    s = "".join(ch for ch in s if ord(ch) < 0x10000)      # drop non-BMP
    s = s.encode("ascii", "ignore").decode()               # drop the rest
    s = re.sub(r"\s+", " ", s).strip()
    return s[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default="")
    ap.add_argument("--out", default=os.path.join(BLOG, "_data", "trending.json"))
    a = ap.parse_args()

    if a.run_dir:
        files = glob.glob(os.path.join(a.run_dir, "data", "repo_data_*.json"))
    else:
        files = glob.glob(os.path.join(RUNS, "**", "data", "repo_data_*.json"), recursive=True)
        files = sorted(files, key=os.path.getmtime)
    if not files:
        raise SystemExit("no repo_data json found")

    src = files[-1]
    rows = json.load(open(src))
    items = []
    for r in rows:
        full = r.get("full_name") or ""
        if not full:
            continue
        items.append({
            "repo": full,
            "url": r.get("url") or f"https://github.com/{full}",
            "desc": ascii_safe(r.get("description")),
            "curators": r.get("curator_count") or 0,
            "stars": r.get("stars_github") or 0,
            "thumb": f"https://opengraph.githubassets.com/1/{full}",
            "signal": r.get("signal") or "overlap",
        })

    payload = {
        "generated": os.path.basename(src),
        "run": os.path.basename(os.path.dirname(os.path.dirname(src))),
        "count": len(items),
        "items": items,
    }
    with open(a.out, "w") as f:
        json.dump(payload, f, indent=1, ensure_ascii=True)
    print(f"wrote {a.out}: {len(items)} repos from {payload['run']}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Collect candidate links for the blog from RSS sources.

Deterministic, no LLM: fetch -> parse -> dedupe -> score -> write _data/inbox.json.
The agent (or the owner) then picks from the inbox and writes a link note.

    python3 scripts/inbox.py            # refresh inbox
    python3 scripts/inbox.py --limit 40 # cap output
    python3 scripts/inbox.py --hours 48 # only recent items

Manual queue: drop {"url": ..., "note": ...} lines into _data/manual_queue.json
(one JSON object per line) — that is how X bookmarks arrive until the API keys exist.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (compatible; bloggista-pipeline/1.0)"}
NS = {"atom": "http://www.w3.org/2005/Atom", "dc": "http://purl.org/dc/elements/1.1/"}


def load_yaml_simple(path):
    """Tiny YAML reader for the flat sources.yml shape (no pyyaml dependency)."""
    import json as _json
    out = {"feeds": [], "boost_keywords": {}, "drop_keywords": []}
    section = None
    entry = None
    with open(path) as f:
        for raw in f:
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if re.match(r"^\S", line):
                key = line.split(":")[0].strip()
                section = key
                if key == "feeds":
                    entry = None
                continue
            body = line.strip()
            if section == "feeds" and body.startswith("- "):
                entry = {}
                out["feeds"].append(entry)
                body = body[2:]
            if section == "feeds":
                if entry is None:
                    continue
                m = re.match(r"^(\w+):\s*(.*)$", body)
                if m:
                    k, v = m.group(1), m.group(2).strip()
                    if k == "tags":
                        v = [t.strip() for t in v.strip("[]").split(",") if t.strip()]
                    entry[k] = v
            elif section == "boost_keywords":
                m = re.match(r'^"?([^":]+)"?:\s*([\d.]+)$', body)
                if m:
                    out["boost_keywords"][m.group(1).lower()] = float(m.group(2))
            elif section == "drop_keywords":
                if body.startswith("- "):
                    out["drop_keywords"].append(body[2:].strip().strip('"'))
    return out


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def strip_html(s):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"&[a-zA-Z]+;", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_feed(xml_bytes, source):
    items = []
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return items

    # RSS 2.0
    for it in root.iter("item"):
        items.append({
            "title": strip_html((it.findtext("title") or "").strip()),
            "url": (it.findtext("link") or "").strip(),
            "summary": strip_html(it.findtext("description") or "")[:500],
            "published": (it.findtext("pubDate") or "").strip(),
            "source": source["name"],
            "tags": source.get("tags", []) or [],
            "weight": float(source.get("weight", 1.0) or 1.0),
        })
    # Atom
    for it in root.iter("{http://www.w3.org/2005/Atom}entry"):
        link = ""
        for l in it.findall("{http://www.w3.org/2005/Atom}link"):
            if l.get("rel") in (None, "alternate"):
                link = l.get("href") or ""
                break
        items.append({
            "title": strip_html((it.findtext("{http://www.w3.org/2005/Atom}title") or "").strip()),
            "url": link,
            "summary": strip_html(it.findtext("{http://www.w3.org/2005/Atom}summary") or it.findtext("{http://www.w3.org/2005/Atom}content") or "")[:500],
            "published": (it.findtext("{http://www.w3.org/2005/Atom}published") or it.findtext("{http://www.w3.org/2005/Atom}updated") or "").strip(),
            "source": source["name"],
            "tags": source.get("tags", []) or [],
            "weight": float(source.get("weight", 1.0) or 1.0),
        })
    return items


def parse_date(s):
    if not s:
        return None
    try:
        dt = parsedate_to_datetime(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(s.replace("+00:00", "Z"), fmt)
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except Exception:
            continue
    return None


def existing_urls():
    """Every URL already published as a link note."""
    seen = set()
    for path in glob.glob(os.path.join(ROOT, "_links", "*.md")):
        with open(path, encoding="utf-8", errors="replace") as f:
            head = f.read(600)
        m = re.search(r"^url:\s*(\S+)\s*$", head, re.M)
        if m:
            seen.add(m.group(1).strip().strip('"'))
    return seen


def manual_queue():
    path = os.path.join(ROOT, "_data", "manual_queue.json")
    out = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


def score(item, boost, drop):
    text = (item["title"] + " " + item["summary"]).lower()
    for d in drop:
        if d.lower() in text:
            return None
    s = item["weight"]
    hits = []
    for kw, w in boost.items():
        if kw in text:
            s += w
            hits.append(kw)
    item["score"] = round(s, 2)
    item["matched"] = hits
    return item


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--hours", type=int, default=72)
    ap.add_argument("--out", default=os.path.join(ROOT, "_data", "inbox.json"))
    a = ap.parse_args()

    cfg = load_yaml_simple(os.path.join(ROOT, "_data", "sources.yml"))
    keep = existing_urls()
    cutoff = datetime.now(timezone.utc) - timedelta(hours=a.hours)

    candidates, errors, per_source = [], [], {}
    for src in cfg["feeds"]:
        try:
            items = parse_feed(fetch(src["url"]), src)
            per_source[src["name"]] = len(items)
            candidates.extend(items)
        except Exception as e:
            per_source[src["name"]] = 0
            errors.append(f"{src['name']}: {type(e).__name__}")

    for q in manual_queue():
        candidates.append({
            "title": q.get("title") or q.get("url", ""),
            "url": q.get("url", ""),
            "summary": q.get("note", ""),
            "published": q.get("added", ""),
            "source": q.get("source", "manual"),
            "tags": q.get("tags", []),
            "weight": 2.0,
        })

    seen_urls, scored = set(), []
    for it in candidates:
        url = it["url"].split("?")[0].rstrip("/")
        if not url or url in seen_urls or it["url"] in keep:
            continue
        dt = parse_date(it["published"])
        if dt and dt < cutoff:
            continue
        seen_urls.add(url)
        it["id"] = hashlib.sha1(url.encode()).hexdigest()[:10]
        it["published_iso"] = dt.isoformat() if dt else ""
        res = score(it, cfg["boost_keywords"], cfg["drop_keywords"])
        if res:
            scored.append(res)

    scored.sort(key=lambda x: (-x["score"], x["published_iso"]), reverse=False)
    scored = sorted(scored, key=lambda x: (-x["score"], x["published_iso"]))
    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "per_source": per_source,
        "errors": errors,
        "count": len(scored[: a.limit]),
        "items": scored[: a.limit],
    }
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"per_source": per_source, "candidates": len(scored), "written": out["count"], "errors": errors}, indent=1))


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Pull X bookmarks / likes (OAuth2 user context) and turn them into blog link notes.

    python3 scripts/x_bookmarks.py --list --source bookmark
    python3 scripts/x_bookmarks.py --list --source like
    python3 scripts/x_bookmarks.py --write --source like --limit 10

Auth: /opt/data/x_tokens.json (scopes tweet.read users.read bookmark.read like.read offline.access).
Refreshes automatically from the stored refresh_token.
"""
import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

KEYS = "/opt/data/x.keys"
TOKENS = "/opt/data/x_tokens.json"
BLOG = "/opt/data/projects/bloggista"
API = "https://api.x.com/2"


def keys():
    kv = {}
    for line in open(KEYS):
        if "=" in line:
            k, v = line.strip().split("=", 1)
            kv[k] = v
    return kv


def refresh_if_needed():
    t = json.load(open(TOKENS))
    if time.time() < t.get("saved_at", 0) + t.get("expires_in", 7200) - 120:
        return t["access_token"]
    k = keys()
    body = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": t["refresh_token"],
        "client_id": k["X_CLIENT_ID"],
    }).encode()
    basic = base64.b64encode(f"{k['X_CLIENT_ID']}:{k['X_CLIENT_SECRET']}".encode()).decode()
    req = urllib.request.Request(f"{API}/oauth2/token", data=body, headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": "Basic " + basic,
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        new = json.loads(r.read().decode())
    new["saved_at"] = int(time.time())
    json.dump(new, open(TOKENS, "w"), indent=1)
    os.chmod(TOKENS, 0o600)
    print("token refreshed")
    return new["access_token"]


def api(path, token):
    req = urllib.request.Request(API + path, headers={
        "Authorization": f"Bearer {token}",
        "User-Agent": "hermes-bookmarks/1.0",
    })
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:400]
        if e.code == 402:
            sys.exit("402 credits depleted - buy credits at console.x.com (Billing -> Credits)")
        if e.code == 403:
            sys.exit(f"403 - token lacks the scope for this endpoint: {body}")
        if e.code == 429:
            sys.exit("429 rate limited - try later")
        sys.exit(f"HTTP {e.code}: {body}")


def me(token):
    d = api("/users/me", token)
    return d["data"]["id"], d["data"]["username"]


def collect(token, uid, source, limit):
    path = "bookmarks" if source == "bookmark" else "liked_tweets"
    out, pagination = [], None
    while len(out) < limit:
        q = {"max_results": min(100, max(5, limit - len(out))),
             "tweet.fields": "created_at,text,entities",
             "expansions": "author_id",
             "user.fields": "username,name"}
        if pagination:
            q["pagination_token"] = pagination
        d = api(f"/users/{uid}/{path}?" + urllib.parse.urlencode(q), token)
        users = {u["id"]: u for u in (d.get("includes") or {}).get("users", [])}
        for t in d.get("data", []) or []:
            t["_author"] = (users.get(t.get("author_id")) or {}).get("username", "")
            out.append(t)
        pagination = (d.get("meta") or {}).get("next_token")
        if not pagination:
            break
    return out[:limit]


def links_of(tweet):
    urls = [u.get("expanded_url") or u.get("url") for u in (tweet.get("entities") or {}).get("urls", [])]
    return [u for u in urls if u and "twitter.com" not in u and "x.com/" not in u]


def existing_targets():
    seen = set()
    d = os.path.join(BLOG, "_links")
    for name in os.listdir(d):
        if name.endswith(".md"):
            head = open(os.path.join(d, name), encoding="utf-8", errors="replace").read(900)
            m = re.search(r'^link:\s*"?([^"\s]+)"?', head, re.M)
            if m:
                seen.add(m.group(1).rstrip("/").lower())
    p = os.path.join(BLOG, "_data", "posted_repos.txt")
    if os.path.exists(p):
        for line in open(p):
            if line.strip():
                seen.add("https://github.com/" + line.strip().lower().rstrip("/"))
    return seen


def slugify(url):
    raw = re.sub(r"https?://(www\.)?", "", url).strip("/")
    host, *rest = raw.split("/")
    tail = rest[-1] if rest else ""
    s = re.sub(r"[^a-z0-9]+", "-", (host.split(".")[0] + "-" + tail).lower()).strip("-")
    return (s[:48] or "x-note")


def write_notes(items, source):
    seen = existing_targets()
    made = []
    for t in items:
        links = [l for l in links_of(t) if l.rstrip("/").lower() not in seen]
        if not links:
            continue
        link = links[0]
        single = " ".join((t.get("text") or "").split())
        if not single:
            continue
        title = single[:90].rstrip() + ("…" if len(single) > 90 else "")
        created = (t.get("created_at") or datetime.now(timezone.utc).isoformat())[:10]
        path = os.path.join(BLOG, "_links", f"{created}-{slugify(link)}.md")
        if os.path.exists(path):
            continue
        author = t.get("_author") or "unknown"
        quote = single.replace('"', "'")[:280]
        fm = ["---", f'title: "{title}"', f"date: {created} 12:00:00 -0500",
              f"link: {link}", f'source: "X @{author}"', f"via: {source}",
              f"tags: [{source}, x]", f'quote: "{quote}"', "---"]
        body = (f"Kept from X — @{author}.\n\n"
                f"[Original post](https://x.com/{author}/status/{t.get('id')}) · "
                f"[the link]({link})\n")
        open(path, "w").write("\n".join(fm) + "\n\n" + body)
        seen.add(link.rstrip("/").lower())
        made.append((os.path.basename(path), link))
        if len(made) >= 20:
            break
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--source", choices=["bookmark", "like"], default="bookmark")
    ap.add_argument("--limit", type=int, default=50)
    a = ap.parse_args()

    token = refresh_if_needed()
    uid, uname = me(token)
    print(f"account: @{uname} ({uid}) | source: {a.source}")

    items = collect(token, uid, a.source, a.limit)
    print(f"fetched {len(items)} items")
    seen = existing_targets()
    fresh = [t for t in items if any(l.rstrip("/").lower() not in seen for l in links_of(t))]
    print(f"with a link not yet on the blog: {len(fresh)}")

    for t in fresh:
        print(f"\n{(t.get('created_at') or '')[:10]} @{t['_author']} — {t['text'][:100].replace(chr(10), ' ')}")
        for l in links_of(t):
            print("    ->", l)

    if a.write:
        made = write_notes(fresh, a.source)
        print(f"\nwrote {len(made)} notes")
        for name, link in made:
            print(f"  + _links/{name}  ({link[:60]})")


if __name__ == "__main__":
    sys.exit(main())

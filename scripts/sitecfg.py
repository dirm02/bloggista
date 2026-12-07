#!/usr/bin/env python3
"""One place that knows where the site lives.

Generated pages were written with a hardcoded `/bloggista/` prefix, which is the
GitHub Pages project path. On a custom domain the site sits at the root, so every
one of those links has to change — and it must change back if we ever revert.

    from sitecfg import BASE, fix
    body = fix(body)          # '/bloggista/x' -> '<baseurl>/x'

`BASE` is read from _config.yml (`baseurl:`), so flipping the domain is a config
edit, not a code edit.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "_config.yml")
HARDCODED = "/bloggista/"


def baseurl():
    try:
        cfg = open(CONFIG, encoding="utf-8").read()
    except OSError:
        return ""
    m = re.search(r'^baseurl:\s*"?([^"\n#]*)"?', cfg, re.M)
    return (m.group(1).strip() if m else "").rstrip("/")


BASE = baseurl()


def fix(html):
    """Rewrite the project-path prefix to whatever baseurl currently is."""
    if BASE == "/bloggista":
        return html
    return html.replace(HARDCODED, f"{BASE}/")


def site_url(path=""):
    return f"{BASE}/{path.lstrip('/')}" if BASE else f"/{path.lstrip('/')}"

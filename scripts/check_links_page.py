#!/usr/bin/env python3
"""Fail the build if /links/ drifts back to the layout the owner rejected.

Settled design: notes only, a Picks button and a Trends button, no raw ranking slab.
Runs from build.sh, so a regression is caught before it is published.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "links.md"), encoding="utf-8").read()
bad = []
if "Picks by shelf" not in src:
    bad.append("missing the 'Picks by shelf' button")
if "Every run, batched by date" not in src:
    bad.append("missing the 'Every run, batched by date' button")
for marker in ("site.data.trending", "top 60", "col-lg-3", "ranked in the latest"):
    if marker in src:
        bad.append(f"raw-ranking layout is back ({marker})")
if bad:
    print("links.md FAILED the layout guard:")
    for b in bad:
        print("  -", b)
    sys.exit(1)
print("links.md layout ok")

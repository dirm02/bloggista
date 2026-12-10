#!/usr/bin/env python3
"""Render ```mermaid blocks in _posts to local SVG files via a self-hosted Kroki.

Kroki runs on the apps VM (127.0.0.1:8000) and is not reachable from this box, so the
request is piped through apps-ssh on stdin — no public exposure, no LAN binding.

    python3 scripts/kroki_render.py [--force]

Each block becomes:

    <figure class="my-4">
      <img ...>
      <figcaption>...</figcaption>
    </figure>

Caption comes from an optional HTML comment directly above the fence:
    <!-- caption: The retrieval path -->
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "_posts"
OUT = ROOT / "assets" / "diagrams"
SSH = "/opt/data/bin/apps-ssh"
FENCE = re.compile(r"(?:<!--\s*caption:\s*(?P<cap>.*?)\s*-->\s*\n)?```mermaid\n(?P<body>.*?)```", re.S)


def render(body: str) -> str:
    cmd = ("curl -sS -m 90 -X POST http://127.0.0.1:8000/mermaid/svg "
           "-H 'content-type: text/plain' --data-binary @-")
    p = subprocess.run([SSH, cmd], input=body.encode(), capture_output=True, timeout=150)
    out = p.stdout.decode("utf-8", "replace")
    if not out.lstrip().startswith("<svg"):
        raise RuntimeError((out or p.stderr.decode())[:300])
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-render even if the SVG exists")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    total = 0
    for post in sorted(POSTS.glob("*.md")):
        text = post.read_text(encoding="utf-8")
        blocks = list(FENCE.finditer(text))
        if not blocks:
            continue
        slug = post.stem
        pieces: list[tuple[str, str, str]] = []
        for i, m in enumerate(blocks, 1):
            body, cap = m.group("body"), (m.group("cap") or "").strip()
            svg_path = OUT / f"{slug}-{i}.svg"
            if a.force or not svg_path.exists():
                try:
                    svg_path.write_text(render(body), encoding="utf-8")
                except Exception as exc:  # noqa: BLE001
                    print(f"  ! {slug} block {i}: {exc}")
                    continue
            alt = cap or f"{slug} diagram {i}"
            fig = (
                '<figure class="my-4">\n'
                f'  <img src="/assets/diagrams/{svg_path.name}" alt="{alt}" '
                'class="img-fluid rounded border" style="border-color:#243049!important">\n'
                + (f'  <figcaption class="small text-muted mt-2">{cap}</figcaption>\n' if cap else "")
                + "</figure>"
            )
            pieces.append((m.group(0), fig, svg_path.name))

        for raw, fig, _ in pieces:
            text = text.replace(raw, fig, 1)
        if pieces:
            post.write_text(text, encoding="utf-8")
            total += len(pieces)
            print(f"{post.name}: {len(pieces)} diagram(s)")

    print(f"\n{total} diagram(s) rendered into {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

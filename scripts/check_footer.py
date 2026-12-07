#!/usr/bin/env python3
"""Guard the footer: the right six icons, pointing at the right places.

`footer-links: email: none` used to render `mailto:none` because Liquid treats the
string "none" as truthy. Deleting a key is the only way to remove an icon, so this
check fails the build if a placeholder or a dropped network comes back.

    python3 scripts/check_footer.py [path/to/_site/index.html]
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site", "index.html")

EXPECTED = {
    "email": "mailto:mohamad.hermes.bot@gmail.com",
    "x": "https://x.com/Larry_647",
    "discord": "https://discord.gg/NP6uz386r",
    "github": "https://github.com/dirm02",
    "linkedin": "https://www.linkedin.com/in/mohamad-dirieh-461a732ba/",
    "rss": "/feed.xml",
}
FORBIDDEN = ("instagram.com", "facebook.com", "twitter.com", "mailto:none", "/none")


def main():
    if not os.path.exists(PAGE):
        sys.exit(f"footer guard: {PAGE} not built yet")
    html = open(PAGE, encoding="utf-8", errors="ignore").read()
    icons = re.findall(r'<a class="footer-icon-links" href="([^"]+)"', html)

    problems = []
    for name, href in EXPECTED.items():
        if href not in icons:
            problems.append(f"missing {name} -> {href}")
    for bad in FORBIDDEN:
        if bad in icons:
            problems.append(f"forbidden link present: {bad}")
    if len(icons) != len(EXPECTED):
        problems.append(f"{len(icons)} footer links, expected {len(EXPECTED)}: {icons}")

    if problems:
        print("footer FAILED the guard:")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print(f"footer ok: {len(icons)} links -> {', '.join(EXPECTED)}")


if __name__ == "__main__":
    main()

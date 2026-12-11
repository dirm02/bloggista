---
title: kicad-happy gives your coding agent opinions about your schematic
date: "2026-12-11 06:25:00 -0500"
link: "https://github.com/aklofas/kicad-happy"
source: curator overlap (1 curator)
tags: [kicad, agents, hardware]
shot: /assets/shots/aklofas-kicad-happy.png
image: /assets/og/2026-12-11-kicad-happy.png
---

The useful thing about a schematic review is that it is mostly mechanical: parse the netlist, trace power rails, check every IC has decoupling, confirm the regulator can actually supply the load. kicad-happy packages that as agent skills for Claude Code and Codex — schematic analysis, PCB layout review, EMC pre-compliance, SPICE, datasheet pulls and JLCPCB/DigiKey sourcing — and runs as GitHub Actions or a standalone script. MIT, Python, and it dumps its reasoning, e.g. counting 16 caps for 10 µF total on a 5 V rail. It is a second pair of eyes, not a sign-off: verify nets against the datasheet before you order boards.

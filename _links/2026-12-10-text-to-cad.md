---
title: text-to-cad turns a prompt into a real CAD file you can print
date: "2026-12-10 13:10:00 -0500"
link: "https://github.com/earthtojake/text-to-cad"
source: curator overlap (1 curator)
tags: [cad, 3d-printing, llm]
shot: /assets/shots/earthtojake-text-to-cad.png
image: /assets/og/2026-12-10-text-to-cad.png
---

Most "AI CAD" demos produce a mesh that looks right and cannot be machined. text-to-cad targets parametric CAD instead, driving a Codex-style loop against a real geometry kernel so the output is editable and exportable rather than a lump of triangles. It installs from a shell script and ships docs and a W16 engine example; the honest caveat is that a generated part still needs a human checking tolerances before you trust it near a printer or a mill.

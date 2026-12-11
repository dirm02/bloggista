---
title: ha-llmvision turns your cameras into something that can describe what it saw
date: "2026-12-11 06:20:00 -0500"
link: "https://github.com/valentinfrlch/ha-llmvision"
source: curator overlap (2 curators)
tags: [home-assistant, llm, cameras]
shot: /assets/shots/valentinfrlch-ha-llmvision.png
image: /assets/og/2026-12-11-ha-llmvision.png
---

Frigate tells you a person walked up the drive; it cannot tell you it was the courier leaving a box in the rain. This HACS integration feeds images, live camera frames and Frigate events to a multimodal model and keeps a timeline of what it saw, remembering people, pets and objects between events. Providers are bring-your-own — OpenAI, Anthropic, Gemini, Groq, Azure, Ollama, LocalAI — which is also the honest caveat: every analysed frame leaves your network for whichever endpoint you picked. Point it at a local model or accept the bill.

---
title: WireGuard v2, and what post-quantum does to a 4-message handshake
date: "2026-12-04 09:25:00 -0500"
link: "https://lists.zx2c4.com/pipermail/wireguard/2026-December/009817.html"
source: Lobsters → wireguard list
tags: [wireguard, crypto]
image: /assets/og/2026-12-04-wireguard-v2-thread.png
---

Reading the WireGuard list is the cheapest way to understand where the protocol is actually going, as opposed to what blog posts claim.

The interesting tension: PQ key exchange inflates the handshake, and WireGuard's whole design bet is a tiny, fixed 4-message exchange that any router can afford. Bigger packets versus smaller state — that trade gets decided here, by Donenfeld and a dozen people who have read the code.

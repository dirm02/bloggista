---
title: Tailscale ships post-quantum key exchange
date: "2026-12-04 09:10:00 -0500"
link: "https://tailscale.com/blog/pqc-key-exchange"
source: Tailscale Blog
tags: [wireguard, privacy, infra]
image: /assets/og/2026-12-04-tailscale-post-quantum.png
---

WireGuard's handshake is not post-quantum secure — record traffic now, decrypt later. Tailscale v1.106 moves its control-plane and data-plane handshakes to hybrid PQ key exchange.

Why I care: my home server is reachable over a tailnet-style tunnel, and "the cipher is fine, the key exchange is not" is exactly the kind of thing that ages badly. Worth turning on rather than reading about in 2031.

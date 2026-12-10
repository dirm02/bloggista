---
title: "Week one: post-quantum tunnels, hijacked build agents, and the contact center that sounds perfect"
date: "2026-12-05 09:00:00 -0500"
description: Seven links from the first week of keeping this thing — crypto migrations, a CI box owned by strangers, and what voice agents actually break on.
tags: [weekly, security, voice]
image: /assets/og/2026-12-05-week-one-links.png
---

A week of reading, filtered down to the things that changed how I think about the setup I run. The full list lives on [the links page](/links/); here is what it adds up to.

<figure class="my-4">
  <img src="/assets/diagrams/2026-12-05-week-one-links-1.svg" alt="The response order that came up three times this week" class="img-fluid rounded border" style="border-color:#243049!important">
  <figcaption class="small text-muted mt-2">The response order that came up three times this week</figcaption>
</figure>

**The cryptography under our tunnels is being replaced while we sleep.** Tailscale [moved its handshakes to hybrid post-quantum key exchange](/links/2026/12/04/tailscale-post-quantum/) in v1.106, and WireGuard's own list is working through [what PQ does to a four-message handshake](/links/2026/12/04/wireguard-v2-thread/). The point is not "the sky is falling" — it is that the tools I rely on for reaching my own server are shipping changed packet sizes and key formats right now, and I had not been paying attention. LWN's piece on [asymmetric crypto feeling the squeeze](/links/2026/12/04/asymmetric-crypto-squeeze/) is the context for why.

**Self-hosting means the patch clock is yours.** [TeamCity build agents were hijacked through an auth bypass](/links/2026/12/04/teamcity-build-agent-hijack/) — the worst class of server to lose, because build agents hold deploy keys. I run my own stack, so the takeaway is a procedure, not a headline: patch, then rotate everything those agents could reach, then read the logs for the window. [Vibe hacking](/links/2026/12/04/vibe-hacking/) makes the same point from the other side — the skill floor for attacking a small server dropped with the skill floor for operating one. "Nobody will bother" is no longer an assumption available to someone with one exposed machine.

**Voice agents fail on handoff, not voice.** ElevenLabs' own [agentic contact center report](/links/2026/12/04/agentic-contact-center/) says the quiet part: an agent that sounds perfect while routing you nowhere is the failure mode. That matches what I see running reminder calls — the moment the script breaks, the question is who picks it up. And [Voice Code Bench](/links/2026/12/04/voice-code-bench/) joining the Open ASR leaderboard is the measurement I wanted: dictation of code, identifiers and punctuation, not clean read speech.

What I am doing with it: tightening the tunnel crypto, writing down the secret-rotation order for when the next CVE lands, and holding my reminder workflows to "does it hand off cleanly" rather than "does it sound human".

More next week. The pipeline is running; the notes are small and frequent, the roundups are where the thinking happens.

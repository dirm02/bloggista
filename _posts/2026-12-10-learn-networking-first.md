---
title: "Learn networking first, and open Wireshark while you do it"
date: "2026-12-10 18:20:00 -0500"
description: "A seven-minute argument for the least glamorous path into security: networking fundamentals, watched at the packet level instead of memorised as seven abstract layers."
tags: [networking, security, learning]
image: /assets/images/yt-series/net.gif
---

![Animated illustration of a packet travelling through routers](/assets/images/yt-series/net.gif)

The claim is blunt and it's the right one: ask where to start in cybersecurity and the answer is **networking** — not Python, not Kali, not an exploitation framework. Every attack sits on top of a protocol somebody misunderstood.

The failure mode the video names is the one most people actually hit: reading an OSI-model chapter, memorising seven layer names, retaining none of it, because nothing explained *why the layers exist*. The fix is not a better book, it's watching traffic.

<figure class="my-4">
  <img src="/assets/diagrams/2026-12-10-learn-networking-first-1.svg" alt="The learning path the video argues for" class="img-fluid rounded border" style="border-color:#243049!important">
  <figcaption class="small text-muted mt-2">The learning path the video argues for</figcaption>
</figure>

## The loop that works

1. **A structured foundation.** Professor Messer's Network+ material — free, comprehensive, and it explains why rather than just what. No need to sit the exam; use it as a syllabus.
2. **Wireshark open the whole time.** Learn the TCP handshake → filter TCP → watch SYN, SYN-ACK, ACK happen on your own machine. Learn DNS → filter DNS → see the query and response when you type a domain. Learn ARP → watch the broadcast asking who has an address.
3. **Break things in a lab.** Cisco Packet Tracer (free with a Networking Academy account) for topology and configuration; VirtualBox plus a pfSense VM for firewall rules you then deliberately try to bypass.

Subnetting gets its own treatment because it breaks most beginners, and the diagnosis is that people attempt the binary maths before the concept is clear: a subnet mask just divides an address into the network part and the host part. Play with the prefix length, watch hosts and networks change, and the maths stops being arbitrary.

## Where it becomes security work

Two exercises do more than any course:

- Run **Nmap** against your own lab with different scan types while Wireshark is capturing. Seeing the tool's output next to the packets it generated is the moment scanning stops being magic.
- Learn **ARP**, then read about ARP spoofing. ARP has no authentication at all — anything on the local segment can claim to be the gateway. That is a man-in-the-middle attack, and it exists because a 1980s design decision chose simplicity over security.

## The honest caveat

This is a learning-path video, not a technical one — seven minutes of recommendation, no lab walkthrough. Its value is the ordering: fundamentals, then packet-level observation, then deliberately broken labs. The tools are free; the missing ingredient is patience with traffic you can't yet read.

## Credits

Video: [The Best Way To Learn Networking](https://youtu.be/OBqCYxhwR_o) — **CyberFlow**, 19 August 2026, 6:46. Recommendations and framing are the creator's; this summary and any simplification are mine. Watch the original for the full list of resources.

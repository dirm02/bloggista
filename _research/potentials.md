---
title: "Potential products — web apps worth building"
date: 2026-12-05
query: "Serv&Prod-Tools list, web apps, monetisable, audience"
repo_count: 12
layout: study
---

Read through all **527 repos** in your `Serv&Prod-Tools` list, filtered for things that are a
*product* rather than a utility: something with a signup, a bill, or an audience. Trend read
comes from public 2026 write-ups (vendor blogs included — treat their numbers as marketing,
not evidence).

The shortlist is ranked by what you can actually ship alone, and what someone would pay for
without a sales team.

## 1. AI character ad studio — the trend you spotted

Brands are buying synthetic creators, not stock footage. 2026 write-ups consistently describe
AI-UGC as a budget line rather than an experiment: one claims CPA cuts around 30% for
performance advertisers, another argues virtual influencers have moved from novelty to a real
allocation. The interesting gap is **persistence** — an AI persona that stays the same
character across a hundred ads, with consistent face, voice and wardrobe.

- **Build on:** [`Alibaba-Quark/LiveAvatar`](https://github.com/Alibaba-Quark/LiveAvatar) (streaming real-time avatar), [`livekit-examples/meet`](https://github.com/livekit-examples/meet), and your own NanoBanana Studio for stills.
- **Product:** brand uploads product shots → picks or creates a persona → gets N ad variants in 9:16 with captions, hook lines and a consistent character.
- **Money:** per-video credits, then monthly for a brand kit. Comparable tools sell at $30–200/mo per seat.
- **Effort:** high (video pipeline, GPU-ish costs). **Moat:** the persona library, not the model.

## 2. Price-drop alert service

- **Build on:** [`clucraft/PriceGhost`](https://github.com/clucraft/PriceGhost) — self-hosted price tracking already exists.
- **Product:** hosted version. Paste a product URL, get an email or WhatsApp when it drops, plus a history chart nobody else keeps well.
- **Money:** affiliate links on tracked products, free tier capped at 5 items.
- **Effort:** low-medium. **Moat:** retail coverage and alert reliability, not code. This is a traffic play — needs SEO or X distribution.

## 3. Freelancer invoice + quote generator

- **Build on:** [`invoicerr-app/invoicerr`](https://github.com/invoicerr-app/invoicerr), [`al1abb/invoify`](https://github.com/al1abb/invoify), [`VladSez/easy-invoice-pdf`](https://github.com/VladSez/easy-invoice-pdf).
- **Product:** no-signup invoice generator, then an account for recurring clients, reminders and a payment link.
- **Money:** freemium, $5–9/mo, affiliate with Stripe/Wise. Huge search volume, brutal competition.
- **Effort:** low. **Moat:** almost none — win on speed, no-signup and localisation (FR/EN for Canada).

## 4. Usage-based billing for small SaaS

- **Build on:** [`meteroid-oss/meteroid`](https://github.com/meteroid-oss/meteroid), [`killbill/killbill`](https://github.com/killbill/killbill).
- **Product:** metering + invoices + dunning for indie SaaS that outgrew Stripe's flat plans but won't touch an enterprise billing platform.
- **Money:** 1% of billed volume or flat $49/mo. B2B, so ten customers is real revenue.
- **Effort:** medium-high (money means correctness). **Moat:** trust and integration depth — the best of the list commercially, the hardest to sell cold.

## 5. Phone-call voice agent for reminders and renewals

This is your existing Dograh work turned into a product line: MFA compliance calls, appointment
reminders, renewal nudges, in English and French.

- **Build on:** [`bentoml/BentoVoiceAgent`](https://github.com/bentoml/BentoVoiceAgent) as the open reference, your Dograh stack as the engine.
- **Money:** per completed call, or $0.15–0.40 per call minute with a monthly floor. Regulated industries pay for audit trails.
- **Effort:** medium (you already run it). **Moat:** the compliance layer — read the source system after the call, never trust the answer alone.

## 6. File conversion API

- **Build on:** [`C4illin/ConvertX`](https://github.com/C4illin/ConvertX) — 1,000+ formats, self-hosted.
- **Product:** the hosted API + a drag-and-drop page. Developers hate writing ffmpeg and libreoffice pipelines.
- **Money:** per-conversion credits, free first 50. **Effort:** low. **Moat:** margin on compute and staying up — that is a real business for one person.

## 7. Newsletter and mailing-list hosting

- **Build on:** [`knadh/listmonk`](https://github.com/knadh/listmonk) — one binary, already excellent.
- **Product:** managed listmonk. Small publishers don't want to run Postgres and a mailer, and they hate Mailchimp pricing.
- **Money:** $15–49/mo by list size, deliverability setup included. **Effort:** low-medium. **Moat:** reputation management, which is the actual hard part.

## 8. Home inventory for insurance

- **Build on:** [`sysadminsmedia/homebox`](https://github.com/sysadminsmedia/homebox).
- **Product:** photograph a room, get an itemised inventory with serials, photos and replacement values, exportable for a claim. Homeowners only think about this after a flood.
- **Money:** one-off $29 report or $8/mo. Boring, unsexy, defensible.
- **Effort:** low. **Moat:** speed of capture on mobile; the buyer is anxious and price-insensitive.

## What I would not build

The thin AI wrapper — one prompt behind a UI. 2026 commentary calls that the clearest losing
lane: zero moat, killed by the next model release, saturated on Product Hunt. Everything above
survives because the hard part is *not* the model: deliverability, compliance, retail coverage,
or reliability.

## Ranking for one person shipping alone

1. **Phone-call voice agents** — you already run the stack, and businesses pay per call.
2. **AI character ad studio** — the trend you identified; highest upside, heaviest pipeline.
3. **File conversion API** — cheapest to launch, real developer demand.
4. **Home inventory** — quiet, one-off revenue, almost no competition on the "insurance claim" angle.
5. **Managed listmonk** — good recurring revenue if you can handle deliverability.

## What to post on X

The audience angle is the same as the product angle: show the thing working.

- "POV: a brand brief for 3 ad variants, delivered as 3 videos with the same AI character" — 15-second screen recording, no commentary.
- "Every price tracker I tried dies after a year. Built mine to survive retailer changes." — build-in-public thread with the actual failure list.
- "I replaced a $700/mo enterprise billing platform with 200 lines and a webhook." — developers argue in the replies, which is the point.

Sources for the trend claims, to check rather than trust: [Hoox on AI UGC](https://www.hoox.video/en/blog/why-brands-are-scaling-campaigns-with-ai-ugc-in-2),
[Digital Applied 2026 playbook](https://www.digitalapplied.com/blog/ai-influencer-creator-marketing-2026-playbook),
[Tagshop AI-UGC stats](https://tagshop.ai/blog/ai-ugc-video-stats-and-facts/),
[Preuve on micro-SaaS lanes](https://preuve.ai/blog/are-micro-saas-ideas-still-profitable-2026).

---
title: "The system design course that stops before the database"
date: "2026-12-10 18:50:00 -0500"
description: "Two hours of foundations and API design, and an honest note that databases, caching and CDNs are in later videos — plus the load-balancing detail most people skip."
tags: [architecture, api, systems]
image: /assets/images/yt-series/sysarch.gif
---

![Animated illustration of a request path across CDN, load balancer, app and database layers](/assets/images/yt-series/sysarch.gif)

**Scope warning first**, because the title oversells it: this video covers foundations and API design only — parts 1–2 of the author's course. Database scaling, caching, CDNs and observability are promised and then deferred to later videos. If you watch it expecting the full pipeline, you'll be disappointed at the 90-minute mark.

What it does cover is solid.

<figure class="my-4">
  <img src="/assets/diagrams/2026-12-10-system-design-course-notes-1.svg" alt="The request path the course builds up" class="img-fluid rounded border" style="border-color:#243049!important">
  <figcaption class="small text-muted mt-2">The request path the course builds up</figcaption>
</figure>

## One box, then split it

The progression starts with everything on a single server — app, database, cache — deliberately, so each piece is visible before it's distributed. Then the tiers separate: web (HTML for browsers, JSON for mobile) from data, because they scale on different curves. Horizontal scaling is what forces a load balancer into existence: three identical servers need something to choose between them, and that thing also gives you failover and the ability to add a fourth.

DNS is the first hop, and every later scaling step is really a change to what that hostname resolves to.

## API style is a design decision, not a preference

- **REST** for CRUD: stateless, fixed response shape, `/v1/` versioning.
- **GraphQL** where REST would need several round trips — one query replaces `/users/123` plus posts plus followers.
- **gRPC** for service-to-service: protobuf over HTTP/2. Its limit is client compatibility, not speed — browsers don't usefully expose HTTP/2 the way gRPC wants, so it stays inside the network and REST stays at the edge.

The detail I'd file away: **GraphQL returns HTTP 200 even when it fails.** Errors arrive in an `errors[]` array with their own status code and path, next to partial data. Any monitoring that treats 200 as success is blind to GraphQL failures.

## Load balancing, seven ways

Each algorithm maps to a condition rather than a taste: round robin for identical specs; least connections for variable-length sessions; least response time for responsiveness plus connection count; IP hash and consistent hashing for stickiness; weights for mixed capacity; geographic routing by client IP.

Health checks are the mechanism behind every failover claim — the balancer probes continuously, stops routing to a dead node, and resumes when the probe passes.

And the part most courses skip: **the load balancer is itself a single point of failure.** Three fixes — redundant balancers, health-check the balancers themselves, and self-heal by replacing the instance.

## Security that belongs in a design review

- **Rate limiting needs three scopes**, and the third one matters: per endpoint, per user/IP, and a global ceiling. Per-IP limits don't stop a botnet where every bot stays under quota.
- **Stored XSS** — a script posted as a comment is persisted by the API, then executed in every reader's browser.
- **CSRF** needs a token beside the cookie; cookie-only session auth lets another site submit a hidden transfer as a logged-in user.
- Defense in depth: CORS pinned to origin, parameterised queries, a WAF, VPN for internal admin endpoints.

## The gap worth naming

Two hours in, "how do you avoid the database being a single point of failure" is answered with *that's a later video*. The diagnosis is still useful — one database behind every API server fails reliability, scalability and security at once, since concentrated traffic is the cheapest thing to attack — but replication and sharding aren't here. I'd pair this with a dedicated database-scaling talk rather than treating it as complete.

## Credits

Video: [System Design Course – APIs, Databases, Caching, CDNs, Load Balancing & Production Infra](https://youtu.be/C842vFY5kRo) — **freeCodeCamp.org**, 16 April 2026, 2h05. The scope limitation is the video's, not a compression error on my side; the technical content above is the instructor's, and the editorial call-outs are mine.

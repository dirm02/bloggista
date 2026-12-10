---
title: "RAG fails in production for the same five reasons"
date: "2026-12-10 18:40:00 -0500"
description: "Notes from a 7h38 course: the chunking ladder, why vector search loses to BM25 on part numbers, and the production details — budgets, fallbacks, regex security — that decide whether a RAG service survives contact with users."
tags: [rag, llm, architecture]
image: /assets/images/yt-series/rag.gif
---

![Animated illustration of documents being indexed and chunks retrieved](/assets/images/yt-series/rag.gif)

The course opens with the line that justifies its length: *"90% of RAG systems out there, they fail in production. And they all fail for the same reasons."* It worked on ten documents; at ten thousand it broke. Everything after that is the list of reasons.

## Chunking is a ladder, not a setting

Four strategies, in order of how much context they preserve:

- **fixed-size** — splits by character count. The demo cuts a policy into "our policy allows up to" and "3 days per week"; both chunks retrieve perfectly and the answer is wrong. The instructor's verdict: *don't use this in production, ever*.
- **recursive** — walks a separator hierarchy (paragraph → sentence → clause → word), degrading instead of cutting mid-thought. 500 tokens with 50 overlap is the demo; the reference card says 500–1,000 for general documents.
- **semantic** — embed each sentence, cut where adjacent similarity drops. For legal and technical text.
- **late chunking** — embed the whole document first, then pool tokens into chunks so each carries document context: **10–12% accuracy** in their test, but only with models that support it.

<figure class="my-4">
  <img src="/assets/diagrams/2026-12-10-rag-fails-in-production-1.svg" alt="Retrieval path — vector and BM25 in parallel, fused, then generated" class="img-fluid rounded border" style="border-color:#243049!important">
  <figcaption class="small text-muted mt-2">Retrieval path — vector and BM25 in parallel, fused, then generated</figcaption>
</figure>

## Vector search has a blind spot

Ask "SQ7742X specs" and vector search returns generic spec documents, because a part number carries no semantics. BM25 catches the exact string. So the answer is hybrid: vector and BM25 results fused with **reciprocal rank fusion**, weighted 50/50 to start (0.3/0.7 when you're semantic-heavy or code/ID-heavy). Recommended `k` is 4, which is lower than most people set.

Two variants worth knowing: **contextual compression** runs an LLM extractor per chunk and cut context from ~1,700 to ~214 characters in the demo, at the cost of extra calls; **contextual retrieval** prepends generated document context before embedding, and Anthropic's numbers are 49% fewer top-20 retrieval failures, 67% with reranking.

## The production half is the useful half

- **Token budgeting before the call** — estimate words × 1.3, reject over-budget requests so an oversized paste costs nothing. The instructor's phrasing is the best part: *a bouncer, not an accountant*.
- **A fallback node in the graph** — primary → fallback → friendly error, so a stack trace never reaches the user.
- **Security as regex in front of the model** — injection patterns, delimiter stripping, PII masking for email, phone, SSN and card. No LLM in that path, deliberately.
- **Cost levers with numbers** — int8 quantization 50–75%, batching 10–30%, caching 10–40%, right-sizing 20–50%.
- **Scaling triggers are symptoms** — queries over 100ms means the index outgrew memory; rising insert latency means a write bottleneck. And BM25 can't update incrementally, so the index rebuilds on writes.

Evaluation is operational rather than benchmark-driven: labeled queries through vector, BM25 and hybrid to see where the right document ranks, plus an LLM grader in the loop that scores retrieved documents and routes to generate, rewrite-and-retry, or fall back. Per call they record five numbers — latency, tokens in, tokens out, error flag, cache hit — and keep latency as a sum and a count, because *you can't average averages*.

## Credits

Video: [Production RAG with LangChain & Vector Databases – Full Course](https://youtu.be/mHxLXzYjQRE) — **freeCodeCamp.org**, 26 May 2026, 7h38. All technical claims above are theirs (quotes verified against the auto-captions); the selection and editing are mine. Worth watching for the hybrid-search build and the End-to-end production build.

---
title: "RAG stacks worth building on our own box"
date: 2026-12-10
query: "rag retrieval augmented generation document qa self hosted"
repo_count: 25
layout: study
---

Short answers first.

**Is RAG a webapp?** No. RAG is a pipeline: ingest → chunk → embed → retrieve → generate. The web UI is an optional skin over it. You can run the same pipeline as a CLI, a Python library, or a web app with a chat box. Every "RAG app" you'll see on GitHub is that pipeline plus a UI, an auth layer and an ingestion queue.

**Does it need its own VM?** No, but it needs RAM. Your apps VM has **4 vCPU / 9 GB RAM / 72 GB free disk**, and already runs Kroki, nanobanana, Dograh notes and a 1 GB login browser. That leaves roughly **5–6 GB** for a RAG stack and embeddings. Anything that documents "16 GB minimum" — RAGFlow is the main one — is not going on this box without evicting something else.

**Does it need a GPU?** No for ingestion and retrieval. Embeddings run on CPU at ~100–300 docs/min for bge-small class models. Generation is the expensive part, and that's either a hosted API (cheap, send only your retrieved chunks) or a local model (needs RAM you don't have).

---

## Fit table for this VM

| stack | RAM idle / ingest | fits 9 GB box? | why |
|---|---|---|---|
| Open WebUI + Docling + Qdrant | ~1.2 / ~2.5 GB | **yes, comfortable** | chat UI you already know, documents attached per-collection |
| AnythingLLM (docker) | ~1.5 / ~2.5 GB | **yes** | simplest "drop PDF, ask question" desktop-grade UX |
| Onyx (ex-Danswer) | ~4 / ~6 GB | tight | best connectors (Slack, Drive, Confluence) — overkill for one user |
| Kotaemon | ~1.5 / ~3 GB | yes | research-grade citations, last push Jul 2026 |
| PrivateGPT | ~2 / ~3.5 GB | yes | API-first, bring your own UI |
| LightRAG | ~0.5 / ~2 GB | **yes** | graph-based retrieval, tiny footprint, CLI/API only |
| RAGFlow | ~8 / ~16 GB | **no** — needs its own VM | deep PDF layout parsing (tables, scans) is its whole point |
| PageIndex | ~0.5 / ~1.5 GB | yes | no vectors at all; reasoning over a document tree |

---

## Tier 1 — pick one of these to actually use

### Open WebUI  ·  160.7k★  ·  Svelte + Python  ·  active daily
The UI half of the answer. Documents tab, per-collection RAG, web search, model switching, multi-user accounts — and it's the interface you'd recognise from Ollama.
**Stack:** `open-webui`, `qdrant`, embedding via Ollama (`bge-m3`) or an API key.
**Fit:** ~1.2 GB idle. Ingests PDFs, DOCX, TXT, MD, code. Citations link back to the chunk.
**Weakness:** chunking is fixed-size — no layout awareness, so scanned PDFs and complex tables come out badly. Pair with Docling if your corpus is paper-heavy.
```bash
docker run -d --name openwebui -p 127.0.0.1:3000:8080 \
  -v openwebui:/app/backend/data --restart unless-stopped \
  ghcr.io/open-webui/open-webui:main
```

### AnythingLLM  ·  69.1k★  ·  Node  ·  active daily
The single-container answer: documents, workspaces, agent tools, and a desktop build if you'd rather keep it off the server. Best "I just want to ask my PDFs" experience of the set.
**Fit:** ~1.5 GB. LanceDB embedded by default — no extra database to run.
**Weakness:** opinionated, harder to script against than an API-first tool.
```bash
docker run -d --name anythingllm -p 127.0.0.1:3001:3001 \
  -v anythingllm:/app/server/storage -e STORAGE_DIR=/app/server/storage \
  --cap-add SYS_ADMIN --restart unless-stopped \
  mintplexlabs/anythingllm
```

### Kotaemon  ·  26k★  ·  Python/Gradio  ·  last push Jul 2026
Built for citation-heavy research: every answer carries the source span, and you can inspect the retrieved graph. Slower release cadence is the trade.
**Fit:** ~1.5 GB. Good with Docling as the parser.

---

## Tier 2 — graph and reasoning retrieval (no chat UI, CLI/API only)

### LightRAG  ·  41.1k★  ·  Python  ·  EMNLP 2025 paper
Builds an entity/relation graph over your corpus and retrieves by both vector and graph neighbourhood. Handles "how does X relate to Y across these 40 documents" far better than chunk similarity.
**Fit:** ~0.5 GB idle; the graph build is CPU-heavy but brief. Needs an LLM for extraction — API calls during ingest, so cost attention.
**Why you'd pick it:** your questions are comparative rather than lookup.

### PageIndex  ·  40.9k★  ·  Python
Vectorless: it builds a hierarchical index of the document and lets the model *reason* about which section to open. No embedding model, no vector DB, no chunk-size tuning.
**Fit:** tiny (~0.5 GB). Excellent for long structured documents (papers, specs, contracts).
**Weakness:** slower per query (reasoning steps), and weaker when your corpus is thousands of short unrelated files.

### Microsoft GraphRAG  ·  37k★  ·  Python
The heavyweight of graph RAG: community detection over an entity graph, summarised per cluster. Strong on "what are the themes across this corpus", expensive to build.

### cognee  ·  33.9k★  ·  Python
Agent memory SDK — if the goal is a persistent memory layer rather than a document Q&A box.

---

## Tier 3 — the ingestion layer (the part that decides quality)

Most bad RAG is bad parsing, not bad retrieval. These are worth installing regardless of which app you pick:

- **Docling** · 71.8k★ · IBM — PDF/DOCX/PPTX → structured markdown with tables and reading order. The default choice now.
- **MinerU** · 85k★ · opendatalab — strongest on scanned and layout-heavy PDFs; heavier, GPU helps.
- **OmniParse** · 7.9k★ — one wrapper over many formats; convenient, less precise.
- **Unstructured** — the classic; slower, broad format coverage.

If your files are ebooks and papers: Docling first, MinerU for the scans.

---

## Tier 4 — storage, if you're building rather than installing

| piece | pick | note |
|---|---|---|
| vector DB | **Qdrant** (36k★, Rust) | one binary, filterable, ~200 MB idle |
| | pgvector (24k★) | if you already run Postgres; one less service |
| | Chroma (29.8k★) | easiest, embedded; fine under ~100k chunks |
| | turbovec (17.5k★) | Rust, TurboQuant — experimental, fast |
| graph DB | FalkorDB (10.6k★) | GraphBLAS-backed, has a RAG toolkit |
| | HelixDB (6.4k★) | OLTP graph + vector in one |
| reranker | bge-reranker / Cohere rerank | the single biggest quality jump after parsing |

Frameworks, if you want to write the pipeline yourself: **LlamaIndex** (53k★), **Haystack** (27k★), **txtai** (13.8k★, all-in-one and underrated), **RAGatouille** (4k★, ColBERT late interaction — last push May 2025, treat as unmaintained).

---

## The recommendation for this box

**Start with Open WebUI + Docling + Qdrant.** ~2.5 GB during ingest, a UI you can hand to anyone, and it leaves 3+ GB so Dograh's voice stack never gets starved. Add a reranker before you add more documents.

**If your corpus is papers and long PDFs and you want citations you can trust**, swap the UI for **Kotaemon** and keep the same Docling/Qdrant backend.

**If you want to ask relational questions** ("which of these 60 papers disagree about X"), run **LightRAG** alongside — it's small enough to justify as a second container.

**Do not** put RAGFlow on this VM. It's excellent at layout-heavy PDFs, but it wants 8–16 GB and a separate stack; that's a second VM, and you should only buy it once the light stack has proven you'll actually use this.

---

## Feeding it: what to actually load

1. **Your own corpus first** — the 32 GitHub lists' descriptions, your blog posts, the transcripts you've already pulled. Small, dense, and you know the right answers.
2. **Reference shelf** — RFCs, the PDFs in `tpn/pdfs`, handwritten notes, scanned docs (needs OCR).
3. **Then** the pile of ebooks. Every thousand documents makes retrieval harder, not better, until you have a reranker and an eval set.

Keep a 20-question test file from the start: ask the same 20 questions after every change. Without it you're tuning on vibes.

---

## The whole list

| Repository | Stars | Language | What it is for | Tier | In my lists |
|---|---|---|---|---|---|
| [open-webui/open-webui](https://github.com/open-webui/open-webui) | 160,754 | Svelte | chat UI with per-collection documents | Tier 1 | AI-automation-web2-3SmartC-Agent, API - Documentation-Testing, Frontend Framework- Libraries |
| [Mintplex-Labs/anything-llm](https://github.com/Mintplex-Labs/anything-llm) | 69,077 | JavaScript | one container, drop-in PDF Q&A | Tier 1 | — |
| [Cinnamon/kotaemon](https://github.com/Cinnamon/kotaemon) | 25,957 | Python | citation-first research UI | Tier 1 | — |
| [onyx-dot-app/onyx](https://github.com/onyx-dot-app/onyx) | 33,749 | Python | connectors to Drive/Slack/Confluence | Tier 1 (heavy) | AI-automation-web2-3SmartC-Agent, Platform -eCommerce-KnowledgeB, Serv&Prod-Tools |
| [zylon-ai/private-gpt](https://github.com/zylon-ai/private-gpt) | 57,678 | Python | API layer, bring your own UI | Tier 1 (API) | — |
| [HKUDS/LightRAG](https://github.com/HKUDS/LightRAG) | 41,103 | Python | graph + vector retrieval | Tier 2 | RAG-KGraph-3DiffSplat |
| [VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex) | 40,947 | Python | vectorless reasoning over a document tree | Tier 2 | RAG-KGraph-3DiffSplat |
| [microsoft/graphrag](https://github.com/microsoft/graphrag) | 36,998 | Python | community detection over an entity graph | Tier 2 | — |
| [topoteretes/cognee](https://github.com/topoteretes/cognee) | 33,934 | Python | agent memory layer | Tier 2 | — |
| [infiniflow/ragflow](https://github.com/infiniflow/ragflow) | 95,421 | Go | deep PDF layout parsing, 16 GB | Tier 2 (heavy) | RAG-KGraph-3DiffSplat |
| [langflow-ai/openrag](https://github.com/langflow-ai/openrag) | 4,717 | Python | single-package agentic RAG | Tier 2 | RAG-KGraph-3DiffSplat |
| [docling-project/docling](https://github.com/docling-project/docling) | 71,808 | Python | PDF/DOCX → structured markdown | Tier 3 | — |
| [opendatalab/MinerU](https://github.com/opendatalab/MinerU) | 85,042 | Python | scanned and layout-heavy PDFs | Tier 3 | AI-automation-web2-3SmartC-Agent, API - Documentation-Testing, Manag- Eng- SocialM-Legal, RAG-KGraph-3DiffSplat |
| [adithya-s-k/omniparse](https://github.com/adithya-s-k/omniparse) | 7,938 | Python | one wrapper over many formats | Tier 3 | RAG-KGraph-3DiffSplat |
| [qdrant/qdrant](https://github.com/qdrant/qdrant) | 35,976 | Rust | vector DB, one binary | Tier 4 | — |
| [pgvector/pgvector](https://github.com/pgvector/pgvector) | 23,996 | C | vectors inside Postgres | Tier 4 | — |
| [chroma-core/chroma](https://github.com/chroma-core/chroma) | 29,856 | Rust | embedded vector store | Tier 4 | — |
| [RyanCodrai/turbovec](https://github.com/RyanCodrai/turbovec) | 17,585 | Rust | Rust vector index (TurboQuant) | Tier 4 | Data analysis, RAG-KGraph-3DiffSplat |
| [FalkorDB/FalkorDB](https://github.com/FalkorDB/FalkorDB) | 10,590 | Rust | graph DB with a RAG toolkit | Tier 4 | RAG-KGraph-3DiffSplat, database-backend baas-SEO-Ads |
| [HelixDB/helix-db](https://github.com/HelixDB/helix-db) | 6,358 | Rust | graph + vector in one store | Tier 4 | AI-automation-web2-3SmartC-Agent, RAG-KGraph-3DiffSplat, database-backend baas-SEO-Ads |
| [run-llama/llama_index](https://github.com/run-llama/llama_index) | 53,212 | Python | framework: document processing | Tier 4 | — |
| [deepset-ai/haystack](https://github.com/deepset-ai/haystack) | 27,202 | Python | framework: pipelines and retrieval | Tier 4 | — |
| [neuml/txtai](https://github.com/neuml/txtai) | 13,829 | Python | all-in-one semantic search | Tier 4 | AI-automation-web2-3SmartC-Agent, RAG-KGraph-3DiffSplat |
| [AnswerDotAI/RAGatouille](https://github.com/AnswerDotAI/RAGatouille) | 3,980 | Python | ColBERT late interaction (stale) | Tier 4 | — |
| [nashsu/llm_wiki](https://github.com/nashsu/llm_wiki) | 22,207 | TypeScript | desktop app, local knowledge base | Tier 2 | RAG-KGraph-3DiffSplat, WindowsTools- Linux-OS |

## Sources

Every star count and last-push date above was read from the GitHub API on 2026-12-10. Most of these repos are in your own `RAG-KGraph-3DiffSplat` list (184 entries, 72 RAG-ish by keyword); the rest are mainstream picks added for comparison.

# Part 4: RAG (Retrieval-Augmented Generation)

> Goal: Give stateless LLMs access to fresh, tenant-scoped data—and know how to debug every stage when answers go wrong.

---

## Slide 1: Parametric vs. Non-Parametric Memory

* **Parametric memory (weights):** Baked in during training; stale after cutoff, hard to audit, cannot enforce per-user ACLs.
* **Non-parametric memory (external stores):** Docs, tickets, runbooks, and APIs fetched at query time.
* **Engineering framing:** Think of RAG as a **dynamic context lookup** before generation, not a replacement for clean source-of-truth systems.

---

## Slide 2: End-to-End RAG Architecture

```mermaid
flowchart LR
    Q["User Query"] --> R["Query Rewrite & ACL Filter"]
    R --> H["Hybrid Search<br/>(Lexical + ANN Vector)"]
    H --> RR["Reranker<br/>(Top-K Selection)"]
    RR --> P["Prompt Assembly<br/>(Bounded Context)"]
    P --> LLM["LLM Inference"]
    LLM --> C["Cited Answer + Abstention"]
```

* Keep **authorization and tenant filters** at the retrieval boundary, not as a polite prompt instruction.
* **Abstention matters:** If retrieved evidence does not support the claim, explicitly say so rather than guessing.

---

## Slide 3: Chunking & Ingestion Hygiene

* **Fixed-size token chunks:** Fast and predictable, but can split tables, code blocks, or causal clauses in half.
* **Structure-aware chunking:** Respect headings, paragraphs, API specs, or semantic boundaries; attach source IDs, timestamps, and versions.
* **Overlap:** Small overlap preserves boundary context without duplicating half the corpus.
* **Freshness pipeline:** Treat ingestion like ETL—handle deletes, tombstones, and doc updates so stale runbooks do not linger.

---

## Slide 4: Hybrid Search & Reranking

| Stage | Strength | Blind Spot |
| :--- | :--- | :--- |
| **Lexical (e.g., BM25)** | Exact error codes, SKUs, IDs, symbols | Misses paraphrases and synonyms |
| **Dense vector (ANN)** | Conceptual similarity, phrasing shifts | Can rank loosely related text too high |
| **Reranker (cross-encoder)** | Scores `(query, chunk)` pairs accurately | Too slow to run over millions of docs directly |

* **Practical pattern:** Pull a wider candidate set via hybrid search (e.g., 30–100 chunks), then rerank down to the tightest 3–8 chunks for the **context window**.

---

## Slide 5: Grounding & Citation Contracts

* **Context rot still applies:** Dumping 20 loosely matched chunks increases **TTFT** and invites contradictions.
* **Source attribution:** Require chunk/document IDs in structured responses so engineers can verify claims in one click.
* **No silent fallback:** Separate *"no relevant docs found"* from *"model answered from general knowledge."*

---

## Slide 6: Common Production Failure Modes

* **Retrieval miss (recall failure):** Right answer exists in the corpus, but chunking or query phrasing never surfaced it.
* **Generation miss (faithfulness failure):** Right chunks arrived, yet the model ignored them or over-extrapolated.
* **ACL leakage:** Shared vector index returns restricted docs across tenants or teams.
* **Stale index drift:** Source docs changed, but re-indexing jobs fell behind.

---

## Slide 7: Speaker Notes & Interview Check

* **Question:** *"A team's RAG bot is hallucinating on internal incidents—how do you isolate the root cause?"*
* **Strong answer:** Split the funnel into **retrieval** and **generation** metrics. Check whether the expected incident doc appears in the top-K candidates before reranking; if it is missing, fix chunking/hybrid retrieval first—prompt tweaks alone will not recover absent context.

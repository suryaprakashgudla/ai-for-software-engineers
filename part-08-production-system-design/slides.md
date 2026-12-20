# Part 8: Production Engineering & System Design

> Goal: Balance latency, cost, reliability, and data freshness—and structure a crisp end-to-end AI system design answer.

---

## Slide 1: Reference Architecture

```mermaid
flowchart LR
    Client --> Edge["API Gateway & Auth"]
    Edge --> Cache{"Exact / Semantic<br/>Cache Hit?"}
    Cache -->|Yes| Resp["Stream Response"]
    Cache -->|No| Router["Model & Route Selector"]
    Router --> RAG["Hybrid Search + Rerank"]
    Router --> MCP["MCP / Tool Layer"]
    RAG & MCP --> LLM["Primary / Fallback LLM"]
    LLM --> Guard["Schema & Policy Check"]
    Guard --> Obs["Traces, Metrics & Evals"]
    Guard --> Resp
```

---

## Slide 2: Cost & Latency Levers

* **Prompt caching:** Reuse static system prefixes and tool specs to cut input cost and TTFT.
* **Model routing:** Send classification, extraction, and simple rewrites to smaller/cheaper models; escalate hard cases.
* **Streaming + progressive UI:** Stream tokens early; show retrieval/tool status so perceived latency stays low.
* **Semantic caching:** Only where staleness and tenant isolation are safe (never across unverified ACLs).

---

## Slide 3: RAG vs. Fine-Tuning vs. Prompting

| Approach | Best When | Weak When |
| :--- | :--- | :--- |
| **Prompting + Context** | Fast iteration, clear rules, small static specs | Large/changing corpora or strict schemas alone |
| **RAG** | Fresh, auditable, ACL-scoped enterprise knowledge | Teaching new output styles or deep domain syntax |
| **Fine-Tuning / LoRA** | Consistent formatting, tone, compact specialist tasks | Frequently changing facts or private per-user data |

---

## Slide 4: Resilience & Degradation Playbook

* **Timeouts & hedged/fallback routes:** Fail over across regions or secondary models on 429/5xx spikes.
* **Graceful degradation:** Return cached/extractive snippets or "search-only" results when generation is degraded.
* **Budget circuit breakers:** Cap per-user/per-tenant token spend and max loop iterations.

---

## Slide 5: 5-Minute System Design Interview Checklist

1. **Clarify constraints:** SLA (TTFT vs. total), concurrency, ACL/PII rules, freshness requirements.
2. **Draw the data path:** Ingestion/re-indexing pipeline separately from the online query path.
3. **Name the hardest trade-off:** Recall vs. cost, strict grounding vs. coverage, autonomy vs. predictability.
4. **Define verification:** Offline evals, canary metrics, rollback triggers, and incident triage split (retrieval vs. generation vs. tool).

---

## Slide 6: Speaker Notes & Interview Check

* **Question:** *"When would you combine RAG and fine-tuning instead of picking one?"*
* **Strong answer:** Use **RAG** to inject current, ACL-filtered facts with citations, and **fine-tuning** (or distillation) to make a smaller model reliably follow a complex domain schema, tool-selection format, or tone at lower cost and latency.

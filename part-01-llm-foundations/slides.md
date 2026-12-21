# **Part 1: AI & LLM Foundations (Expanded Study Guide, Deck & Voiceover Script)**

Built for experienced software engineers (ICs and EMs) who know distributed systems, latency budgets, and APIs—and want to understand what actually happens inside an LLM without pretending to be an ML researcher.

# **Slide 1: The Paradigm Shift — Contracts vs. Distributions**

Mermaid Diagram:

```
flowchart LR
    subgraph Backend["Classical Backend Service"]
        Req1["POST /charge (id=104)"] --> Logic["Deterministic Code + SQL"]
        Logic --> Resp1["Exact Same Result on Retry"]
    end
    subgraph LLM["LLM Inference Service"]
        Req2["POST /classify (prompt + schema)"] --> Weights["Frozen Weights + KV Context"]
        Weights --> Dist["Softmax Probability Distribution"]
        Dist --> Sample["Sampled Next Token (x N)"]
    end
```

* What changes: In deterministic code, correctness is a postcondition (`assert balance_after == balance_before - amount`). In LLM systems, correctness is a statistical envelope across inputs, schemas, and evals.  
* What stays the same: Timeouts, retries, idempotency keys, circuit breakers, auth boundaries, and audit logs.  
* Worked contrast:  
  * Bad framing: "Make the LLM always return valid US state codes."  
  * Engineering framing: "Constrained decoding for syntax \+ allowlist check in app code \+ fallback to human review on unknown codes."

# **Slide 2: Where LLMs Actually Sit in the History of Computing**

* Rules & heuristics: Fast, auditable, zero model cost—great until edge cases explode combinatorially.  
* Classical ML (logistic regression, GBDTs): Still dominates tabular scoring (e.g., ad click/bid shading, fraud risk) where structured features and sub-10ms latency matter.  
* Deep learning / Transformers: Replaced hand-crafted sequence features with learned representations and parallelizable attention.  
* Instruction-tuned LLMs: General-purpose reasoning/language engines—powerful as components, expensive as databases.

# **Slide 3: Tokenization — Why "strawberry" Trips Up Models**

Models never see UTF-8 strings directly; they map text to integer IDs from a vocabulary (often \~32k–128k+ subwords).

Example:

```
Input:  "timeout_ms = 2500"
Tokens: ["time", "out", "_ms", " =", " 25", "00"]   (6 tokens, not 19 chars)
Input:  "ERR_504_GW"
Tokens: ["ERR", "_", "504", "_", "GW"]              (splits identifiers unpredictably)
```

* Cost & context math: Billing and window limits are in tokens, not bytes. Non-English text, code, and dense JSON often tokenize less compactly than prose.  
* Identifier blindness: Split IDs/SKUs/error codes hurt pure semantic matching and make character-level tasks (counting letters, exact regexes) brittle.  
* Prompt bloat: Verbose XML/JSON wrappers can burn 20–40% of your input budget before the actual payload starts.

# **Slide 4: Inside a Forward Pass — Prefill vs. Decode**

Mermaid Diagram:

```
flowchart TB
    Prompt["Prompt (e.g., 4,000 tokens)"] --> Prefill["Prefill Phase<br/>Compute-bound (parallel matrix ops)"]
    Prefill --> KV["Populate KV Cache"]
    KV --> TTFT["TTFT (Time to First Token)"]
    TTFT --> Decode["Decode Loop (1 token at a time)<br/>Memory-bandwidth bound"]
    Decode --> TPOT["TPOT (ms / output token)"]
```

* Prefill (Compute-bound): Processes all input tokens in parallel to compute attention keys/values (KV cache). Long system prompts \+ huge RAG dumps spike TTFT.  
* Decode (Memory-bandwidth-bound): Generates 1 token per step, reading weights and growing KV cache from GPU HBM. Long verbose outputs spike TPOT and total latency.  
* KV cache reality check: Attention state scales with `layers × heads × head_dim × seq_len × batch_size × bytes`. Long contexts \+ high concurrency trigger OOMs or eviction/quantization trade-offs.

# **Slide 5: Embeddings & Vector Space (Concrete Intuition)**

* An embedding model compresses a chunk into a fixed-length float vector (e.g., 768, 1536, or 3072 dims) trained so semantically related passages sit closer together.  
* Worked example:  
  * Chunk A: "Connection pool exhausted; upstream 504" \-\> v\_A  
  * Chunk B: "Worker threads starved waiting on DB" \-\> v\_B  
  * Query: "why are API calls timing out" \-\> q  
  * `cosine(q, v_A)` and `cosine(q, v_B)` are high—but neither proves root cause without checking timestamps and service names.  
* Non-negotiable invariant: Index embeddings and query embeddings must come from the same model (and compatible dimension/normalization settings).

# **Slide 6: Decoding Knobs — Temperature, Top-P & Logprobs**

After the final layer produces logits over the vocabulary, softmax turns them into probabilities; decoding picks the next token.

| Parameter | Mechanism | Practical Effect | Recommended Starting Point |
| :---- | :---- | :---- | :---- |
| Temperature | Divides logits by T before softmax | T \-\> 0 sharpens peaks; T \> 1 flattens tail | 0–0.2 for extraction/routing/SQL; 0.5–0.8 for drafting |
| Top-P | Keeps smallest set of tokens summing to p | Dynamic cutoff (fewer tokens when confident) | Pair with default or modest T; avoid random knob-twiddling |
| Stop sequences / max\_tokens | Hard truncation controls | Prevents runaway loops & billing spikes | Always set explicit output caps |

* Why temperature=0 isn't a silver bullet: Batching variations, MoE routing, and floating-point non-determinism can still produce different outputs across calls. Treat determinism as an eval \+ schema guarantee, not a single flag.

# **Slide 7: Failure Lab — The "Smart" Retry Storm**

* Symptom: P99 latency jumps from 1.8s to 19s, token spend 4x's, and JSON parse errors rise during a traffic spike.  
* Root cause: A service retries failed LLM calls with the same 12k-token prompt and appends a "Previous attempt failed, try harder" note—pushing requests past context/rate limits and starving KV cache.  
* Fix:  
  * Separate transport retries (429/503 with jittered backoff) from semantic retries (max 1–2 schema-repair turns with concise error feedback).  
  * Trim dead context before retrying; fail over to a smaller/secondary route if TTFT breaches SLA.

# **Slide 8: Interview Drill (Senior / Staff)**

* Prompt: "A product team wants to put an LLM in front of a customer-support ticket queue with a 2-second response SLA. What are your first three engineering questions?"  
* Strong answer:  
  * Latency split: Is 2s total completion or TTFT with streaming—and how big is the average prompt \+ retrieved context (prefill cost)?  
  * Actionability: Is this read-only triage/tagging or state-changing (refunds/routing), where schema validation and HITL gates are mandatory?  
  * Failure budget: What is the fallback when the primary model times out or rate-limits (cached taxonomy, keyword queue, or async worker)?

# **Voiceover & Video Script (Target: \~6–7 Minutes, 5–6 YouTube Chapters)**

* 0:00 — Hook & Paradigm Shift (Slides 1–2): "If you've spent years building backend services, your instinct is to treat correctness as a contract. LLMs break that instinct—not because they're magic, but because their core operation is a probability distribution over tokens. You don't need calculus to engineer around them; you need boundaries."  
* 1:15 — Tokenization & Why IDs Break (Slide 3): "Before a model sees a single character, a tokenizer chops it into subword IDs. That's why error codes like ERR\_504\_GW split awkwardly, why code and JSON eat context faster than you expect, and why counting letters is a classic LLM party trick."  
* 2:30 — Prefill, Decode & TTFT (Slide 4): "Every request has two phases. Prefill chews through your prompt in parallel to build the KV cache—that drives Time to First Token. Decode spits out one token at a time, mostly bottlenecked by memory bandwidth. Stuffing 50k tokens of raw docs into every call hurts both latency and concurrency."  
* 4:00 — Embeddings & Decoding Knobs (Slides 5–6): "Embeddings turn text into coordinates for similarity, not truth. And setting temperature to zero helps, but it doesn't turn a GPU cluster into a deterministic SQL engine."  
* 5:15 — Failure Lab & Interview Takeaway (Slides 7–8): "Most production LLM outages aren't 'model hallucinations'—they're retry storms, unbounded prompts, and missing fallbacks. Wire your evals and circuit breakers first."


# Part 1: AI & LLM Foundations (The Mental Model)

> Target audience: Senior/Staff SWEs & EMs moving from deterministic backends to AI systems.

---

## Slide 1: The Paradigm Shift

```mermaid
flowchart LR
    A["Deterministic Code<br/>if/else, SQL, RPC"] --> B["Exact Same Output<br/>Given Same Input"]
    C["LLM Inference<br/>Weights + Context"] --> D["Probability Distribution<br/>Over Next Token"]
```

* **Backend mental model:** Correctness is specified by invariants and contracts.
* **AI mental model:** Correctness is *bounded* by sampling, context quality, and evals.
* **Engineering takeaway:** Wrap non-deterministic calls in typed boundaries (JSON schemas, timeouts, fallbacks).

---

## Slide 2: Evolution in 5 Minutes

* **Rules:** Hand-written heuristics; brittle as edge cases grow.
* **Classical ML:** Feature engineering + tabular/statistical models.
* **Deep Learning:** Representation learning; less manual feature craft.
* **Transformers:** Self-attention over sequences; parallelizable training at scale.

---

## Slide 3: Tokens & Context Windows (RAM Analogy)

* Models do **not** read raw characters or whole words—they operate on token IDs.
* **Context window ≈ per-request scratchpad / RAM:**
  * System instructions + tool definitions + retrieved docs + conversation history + output budget.
* **Failure mode:** *Context rot*—stuffing irrelevant docs degrades reasoning and inflates TTFT/cost.

---

## Slide 4: Embeddings & Vector Space

```mermaid
flowchart TB
    T1["'connection timeout'"] --> E["Embedding Model"] --> V1["[0.12, -0.44, ...]"]
    T2["'socket hang up'"] --> E --> V2["[0.11, -0.41, ...]"]
    V1 & V2 --> S["Cosine Similarity<br/>(Semantic Proximity)"]
```

* Embeddings map text into dense coordinates where **semantic similarity** is geometric distance.
* Unlike exact string/SQL equality, nearby vectors can capture paraphrases—at the cost of approximate matching.

---

## Slide 5: Transformer Intuition (Without Calculus)

* **Self-attention** lets every token dynamically weight which earlier tokens matter for the next prediction.
* Think of it as an **in-context lookup & routing pass** across the prompt, not a permanent database write.
* **Decoder-only LLMs** generate autoregressively: append predicted token -> repeat until stop condition.

---

## Slide 6: Inference Knobs (Temperature & Top-P)

| Knob | What It Controls | Typical Engineering Use |
| :--- | :--- | :--- |
| **Temperature** | Sharpness of the next-token distribution | `0` or low for extraction/routing; higher for ideation |
| **Top-P (nucleus)** | Cumulative probability mass kept for sampling | Caps long-tail garbage tokens |
| **Max tokens / stops** | Hard ceiling on generation length & loops | Prevents runaway billing and truncated JSON |

---

## Slide 7: Speaker Notes & Interview Check

* **Question:** *"If you set `temperature=0`, is an LLM guaranteed to be 100% deterministic?"*
* **Strong answer:** Not always in production—GPU floating-point non-determinism, batching changes, and provider routing can still cause drift. Pair low temperature with **evals and schema validation**.

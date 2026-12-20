# Part 7: Evals, Observability & AI Security

> Goal: Replace "vibe checks" with regression suites, end-to-end traces, and adversarial defenses.

---

## Slide 1: Why "Vibe Checks" Fail in Production

* A prompt that looks great on 5 manual examples can regress after a model snapshot update, chunking tweak, or new doc batch.
* **Treat evals like CI tests:**
  * **Deterministic checks:** JSON validity, regex/SQL syntax, latency budgets, tool-call allowlists.
  * **Retrieval metrics:** Recall@K, MRR, and context precision (from Part 4).
  * **Groundedness / rubric checks:** Claim-to-source alignment and task completion.

---

## Slide 2: Tracing & Observability Pipeline

```mermaid
flowchart LR
    Req["Request + trace_id"] --> GW["Gateway / Router"]
    GW --> Ret["Retrieval Span<br/>(filters, top-K, ms)"]
    Ret --> Gen["LLM Span<br/>(model, TTFT, tokens)"]
    Gen --> Tool["Tool Spans<br/>(status, retries)"]
    Ret & Gen & Tool --> Store["Trace Store + Eval Runner"]
```

* Capture **per-span tokens, TTFT, model version, prompt hash, and retrieved doc IDs**—not just final text.
* **Privacy first:** Redact PII/secrets before logging; sample payloads according to compliance rules.

---

## Slide 3: LLM-as-a-Judge (Used Safely)

| Do | Avoid |
| :--- | :--- |
| Grade against a **rubric + reference context** | Blindly trusting a single "quality score" |
| Calibrate against **human-labeled edge cases** | Using the same model family without bias checks |
| Pair with **code assertions** (schema, citations) | Running expensive judges synchronously on every user click |

---

## Slide 4: Threat Model & AI Security Basics

* **Direct prompt injection:** User tries to bypass system instructions.
* **Indirect prompt injection:** Malicious instructions hidden inside retrieved docs, emails, or web pages.
* **Data exfiltration & poisoning:** Tricking tools into sending secrets outward or corrupting shared memory stores.
* **Defense posture:** Treat model outputs as untrusted; isolate untrusted contexts; enforce auth, rate limits, and egress controls outside the LLM.

---

## Slide 5: Common Production Failure Modes

* **Silent model drift:** Provider updates shift formatting or refusal rates without breaking HTTP 200s.
* **Dataset leakage / staleness:** Eval set only tests happy paths; misses abstention and permission denials.
* **Unredacted telemetry:** Raw prompts containing customer PII land in debug logs.

---

## Slide 6: Speaker Notes & Interview Check

* **Question:** *"How do you roll out a new embedding model or prompt version with zero surprise regressions?"*
* **Strong answer:** Run an offline golden + adversarial eval suite first, then shadow-traffic or canary a small percentage of live requests while comparing citation accuracy, abstention rate, p95 TTFT, and cost per task before full cutover.

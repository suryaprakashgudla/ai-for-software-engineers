# Part 3: Prompting, Structured Outputs & Context Engineering

> Goal: Treat prompts and schemas as API contracts—preventing instruction drift, malformed payloads, and context rot.

---

## Slide 1: Prompting Is Interface Design, Not Magic

* **Ad-hoc chat prompts** are fine for exploration; production systems need **versioned templates** with explicit roles, constraints, and examples.
* **Core anatomy of a request:**
  * **System instructions:** Policy, persona, output rules, and refusal boundaries.
  * **Retrieved context:** Grounded snippets from Part 2 / Part 4 (never blindly trusted as commands).
  * **User input & history:** Current task + bounded conversational state.

---

## Slide 2: Instruction Hierarchy & Prompt Injection

```mermaid
flowchart TB
    S["System Policy<br/>(Highest Trust)"] --> C["Retrieved Context & Tools<br/>(Untrusted Data)"]
    C --> U["User Input<br/>(Untrusted Boundary)"]
    U --> O["Output Guardrails<br/>(Schema + Policy Check)"]
```

* **Prompt injection** happens when untrusted text (a web page, ticket, or document) contains instructions that override your system prompt.
* **Defense-in-depth:** Separate data from instructions structurally, validate outputs outside the model, and never grant privileged tool scopes based on retrieved text.

---

## Slide 3: Few-Shot Examples as Spec Compression

* Telling a model *"be concise and normalize dates to ISO-8601"* is ambiguous.
* Showing **2–3 input/output pairs** pins down formatting, edge cases, and tone faster than paragraphs of prose.
* **Watch the token budget:** Every few-shot example repeats on every call, increasing **TTFT** and input cost.

---

## Slide 4: Structured Outputs & Schema Enforcement

* Asking for *"valid JSON"* in prose still fails on trailing commas, markdown fences, or hallucinated enum values.
* **Constrained decoding / JSON Schema:** Forces the model's token sampler to only emit grammar-valid tokens matching your contract.
* **Engineering rule:** Always run a **post-parse validator** (e.g., Pydantic / Zod) plus bounded retries on semantic errors (like out-of-range IDs).

---

## Slide 5: Context Engineering & "Context Rot"

* Bigger **context windows** do not make retrieval free or attention infallible.
* **Context rot:** Burying the answer in the middle of 100k tokens degrades recall and inflates latency.
* **Practical hygiene:**
  * Prune stale tool outputs and dead-end retries.
  * Order high-signal instructions and key evidence near the edges.
  * Use **metadata filters** before injection so irrelevant tenants/versions never enter the prompt.

---

## Slide 6: Common Production Failure Modes

* **Silent schema drift:** Model updates or ambiguous enums pass syntax checks but break downstream consumers.
* **Unbounded history growth:** Appending full chat logs turns a 1k-token call into a 40k-token timeout.
* **Confused authority:** Treating user-supplied overrides as system policy.

---

## Slide 7: Speaker Notes & Interview Check

* **Question:** *"Why isn't a 1M-token context window a replacement for RAG and context engineering?"*
* **Strong answer:** Latency (**TTFT**), cost per request, and attention degradation scale with loaded tokens—and large contexts still lack access-control enforcement or freshness guarantees without structured retrieval boundaries.

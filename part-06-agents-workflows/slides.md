# Part 6: AI Agents & Workflow Orchestration

> Goal: Separate deterministic pipelines from bounded loops—and know when *not* to use an autonomous agent.

---

## Slide 1: Workflows vs. Agents

* **Workflow (DAG / state machine):** Fixed code path; LLM steps fill slots, classify, or summarize. Predictable latency and cost.
* **Agent (bounded loop):** Model chooses next tool/action dynamically based on observations until a stop condition or budget limit.
* **Rule of thumb:** If you can draw the control flow with `if/else` and queues, ship the workflow first.

---

## Slide 2: The ReAct & State-Machine Loop

```mermaid
flowchart TB
    State[("Persistent State<br/>(goal, step, artifacts)")] --> Plan["Reason / Next Step"]
    Plan --> Act["Tool / API Call"]
    Act --> Obs["Observe Result & Validate"]
    Obs --> Check{"Done or<br/>Budget Hit?"}
    Check -->|No| State
    Check -->|Yes| Final["Return Typed Output"]
```

* **Memory layers:**
  * **Working context:** Active tokens in the current turn.
  * **Episodic / checkpointed state:** Durable DB rows so long tasks survive restarts and retries.
  * **Long-term store:** Curated preferences or facts (gated, never blindly appended).

---

## Slide 3: Core Multi-Step Patterns

* **Routing:** Classify intent up front and dispatch to specialized prompts/pipelines.
* **Orchestrator–worker:** Planner breaks a task into scoped sub-tasks; workers execute in parallel with isolated contexts.
* **Evaluator–optimizer (reflection):** Critic checks output against a rubric/test before returning—capped at 1–2 iterations.

---

## Slide 4: Human-in-the-Loop (HITL) Checkpoints

* **Pause at irreversible boundaries:** External emails, production config changes, financial transfers.
* **Serialize state + diff:** Show the reviewer *what* will be called and *why*, then resume from the checkpoint on approval.
* **Timeouts & SLAs:** Define default rejection/escalation behavior so approvals do not hang queues forever.

---

## Slide 5: Common Production Failure Modes

* **Runaway loops:** Model retries the same failing tool call until token/rate limits explode.
* **Error compounding:** Early hallucinated assumptions poison downstream sub-agents.
* **Unobservable handoffs:** Multi-agent chats hide which step lost the constraint.

---

## Slide 6: Speaker Notes & Interview Check

* **Question:** *"Why do many teams replace 'autonomous multi-agent swarms' with typed state machines in production?"*
* **Strong answer:** Unconstrained agent-to-agent chatter multiplies token cost, TTFT, and debugging surface area. Typed state machines preserve adaptability where needed while keeping retries, checkpoints, schemas, and budgets deterministic.

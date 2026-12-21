# **Section 1: Beginner Mental Model**

Most production reliability comes from deterministic workflows with bounded LLM steps—not open-ended autonomous loops.

When LLMs are integrated into backend infrastructure, the primary point of failure is almost never model intelligence; it is non-determinism cascading across unconstrained control flows. In traditional backend engineering, systems are designed around predictable State Transition Tables, idempotent retries, explicit timeouts, and circuit breakers. Adding an LLM does not alter these foundational requirements.

* **Workflows:** Directed Acyclic Graphs (DAGs) or state machines where transitions are executed via explicit code logic. LLMs act purely as compute nodes executing defined tasks (e.g., entity extraction, summarization, schema normalization).  
* **Agents:** Architectures where an LLM is granted authority over runtime routing, deciding dynamically which tool to call, what arguments to generate, and whether additional iterations are required to complete the objective.  
* **The Production Principle:** Maximize the surface area of deterministic business logic. Restrict agentic autonomy strictly to high-entropy, exploratory tasks where input variance cannot be handled by standard switch statements or heuristics.

# **Section 2: Core Engineering Concepts**

## **Workflows vs. Agents: Architectural Trade-Offs**

| System Attribute | Deterministic Workflow (DAG / State Machine) | Autonomous Agent (Dynamic Loop) |
| :---- | :---- | :---- |
| **Control Flow** | Hardcoded edges defined in source code | LLM decides transition targets at runtime |
| **Latency SLA** | Predictable p50/p99 (sum of known bounded calls) | Highly variable; non-deterministic step counts |
| **Cost Profile** | Deterministic token consumption per transaction | Potential step explosion without hard budgets |
| **Observability** | Standard distributed tracing (e.g., OpenTelemetry) | Dynamic trace graphs; complex step attribution |
| **Ideal Use Case** | Onboarding, invoice parsing, data pipelines | Deep research, exploratory code refactoring |

## **State Machines, Checkpoints & Replay Mechanics**

To survive worker crashes, machine reboots, and third-party rate limits, multi-step LLM operations must maintain a durable state.

* **Append-Only Event Logs:** Record every input, raw model payload, extracted arguments, and tool response in an append-only transaction log.  
* **Checkpoint Invariants:** A step checkpoint must persist:  
  * Full conversation context to that point  
  * Structured tool execution history  
  * Accumulated token counts and financial metrics  
  * Active state machine status (e.g., `PENDING_REVIEW`, `READY_FOR_DISPATCH`)  
* **Durable Resume Semantics:** When a worker picks up an interrupted task, it must reconstruct the runtime environment from the latest snapshot rather than re-executing completed operations. Tool calls with external side effects (e.g., charging a card, sending an email) must be accompanied by an idempotency token stored in the step metadata.

## **Loop Guards, Budgets & Circuit Breakers**

Autonomous execution must be contained within strict invariants to prevent unbounded iteration loops and financial denial-of-service.

* **Hard Step Ceilings:** Absolute limit on loop iterations (e.g., `MAX_STEPS = 6`). If exceeded, the system transitions immediately to a fallback terminal state.  
* **Wall-Clock Deadlines:** Explicit timeout budgets for the overall workflow, independent of individual step retries.  
* **Cost & Token Caps:** Cumulative billing envelopes assigned to each run context. Once crossed, current state is serialized, execution stops, and an alarm triggers.  
* **Thrashing Detectors:** Hash model tool calls and inputs. If the engine executes identical calls with identical parameters multiple times without state progression, open the circuit breaker.

## **Human-in-the-Loop (HITL) Subsystems**

Production architectures treat human interventions as standard, asynchronous state machine transitions, not ad-hoc script pauses.

* **State Persistence:** When an action exceeds an autonomy threshold (e.g., SQL write access, destructive storage mutation, financial transfer above threshold), the engine transitions to `AWAITING_APPROVAL`.  
* **Diff Previews:** Model payloads produce structured schema diffs displaying the proposed state change before and after execution.  
* **Escalation Queues:** Expired approval requests route to designated fallback teams or fail safely after reaching time-to-live thresholds.

# **Section 3: Failure Lab: Infinite Research Loop Burning Quota**

## **Symptom & Outage Profile**

A background customer discovery job consumed 50x its anticipated token quota (\$32.40 instead of \$0.65), hit an infrastructure wall-clock timeout at 15 minutes, and left downstream processing pipelines blocked.

## **Root Cause Analysis**

The orchestrator allowed an LLM agent to refine internal search queries until a "high-confidence candidate" was identified. When queried against a niche domain with zero exact database matches, the agent received empty result lists.

Lacking a convergence check or strict step ceiling, the model concluded that its query phrasing was sub-optimal rather than that the data was absent. It iteratively generated minor semantic permutations of the search string, repeating the cycle 43 times until caught by container eviction.

## **Architectural Remediation**

* **Step Ceilings:** Enforce an unalterable limit of 5 search attempts within the worker runtime.  
* **Diminishing Returns Heuristic:** Track semantic similarity across consecutive tool inputs. If consecutive search queries show high embedding similarity while result sizes remain zero, trigger an immediate break.  
* **Partial Result Emission:** Require the agent to emit a structured partial response indicating missing coverage when tool responses are dry, attaching an explicit confidence score and evidence summary.

# **Section 4: System Design Interview Drill**

## **Scenario Prompt**

"When would you explicitly reject an agentic design in favor of a classic deterministic pipeline?"

## **Target Evaluation Answer**

"I reject an agentic design whenever:

* **SLA Bounds are Fixed:** The business demands tight p95/p99 latency guarantees (e.g., synchronous user-facing API routes under 1,500ms). Dynamic agentic step selection introduces variance that breaks SLA contracts.  
* **Audit & Compliance are Non-Negotiable:** Regulatory requirements mandate deterministic audit trails where every execution branch is verified and code-reviewed prior to deployment.  
* **Path Entropy is Low:** 95% or more of customer payloads map to known paths. Writing deterministic code (or a static DAG with lightweight conditional logic) eliminates hallucinations, reduces token overhead, and drastically simplifies integration testing.

Agents are strictly reserved for low-frequency, high-ambiguity workflows where the problem space cannot be pre-computed into deterministic routes."

## Recommended Video References

- [Machine Learning Engineering for Production LLM Agents (Short)](https://www.youtube.com/shorts/nd8_yyBrtdo)

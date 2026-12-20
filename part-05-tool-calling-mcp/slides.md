# Part 5: Tool Calling & MCP (Model Context Protocol)

> Goal: Let models request structured actions without handing them raw credentials, execution loops, or one-off glue code.

---

## Slide 1: Tool Calling Is a Request, Not Execution

* An LLM does **not** run SQL, call internal APIs, or touch your filesystem directly.
* **The contract:**
  1. Your app declares available tools (name, description, JSON Schema arguments).
  2. The model returns a structured tool-call intent + arguments.
  3. **Your runtime** validates auth/RBAC, executes the call, and returns the tool result as new context.

---

## Slide 2: Why MCP Exists (Decoupling Wiring)

```mermaid
flowchart LR
    Host["AI Host / Client<br/>(App, IDE, Agent)"] <-->|MCP| S1["MCP Server:<br/>Docs / Tickets"]
    Host <-->|MCP| S2["MCP Server:<br/>DB / Metrics"]
    Host <-->|MCP| S3["MCP Server:<br/>Internal APIs"]
```

* Before standardization, every client + tool pair needed custom glue code and inconsistent schemas.
* **MCP (Model Context Protocol)** standardizes how hosts discover and invoke **tools, resources, and prompts** across boundaries.
* **Engineering view:** Treat MCP servers like internal microservices—version them, scope tokens, and audit every call.

---

## Slide 3: Designing Good Tool Interfaces

* **Fewer, sharper tools beat 40 overlapping wrappers.** Ambiguous tool names cause wrong routing.
* **Idempotency keys:** Crucial for side-effecting actions (refunds, tickets, deploys) when retries happen.
* **Bounded payloads:** Return concise, paginated summaries instead of raw 500 KB dumps that trigger context rot.

---

## Slide 4: Auth & Execution Boundaries

| Concern | Wrong Boundary | Safer Boundary |
| :--- | :--- | :--- |
| **Credentials** | Prompting with API keys or DB URLs | Out-of-band secrets in the tool/MCP server |
| **Permissions** | Shared service account for all users | Per-user / per-tenant token propagation |
| **Destructive ops** | Auto-executing deletes or writes | Read-only by default + explicit approval gate |

---

## Slide 5: Common Production Failure Modes

* **Schema/argument mismatch:** Missing required fields or hallucinated enum values after API changes.
* **Over-privileged servers:** Broad read/write tokens expose sensitive data via indirect prompt injection.
* **Silent partial failures:** A tool times out mid-batch, and the model summarizes the incomplete result as complete.

---

## Slide 6: Speaker Notes & Interview Check

* **Question:** *"How do you prevent a prompt injection inside a retrieved ticket from exfiltrating data via a tool?"*
* **Strong answer:** Enforce least-privilege scopes on tools, require human-in-the-loop confirmation for external writes/sends, validate destinations against allowlists in code, and never let untrusted text alter OAuth scopes.

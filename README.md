# **AI Systems Architecture for Software Engineers**

Practical, production-grade applied LLM engineering curriculum designed for backend practitioners, systems architects, and engineering managers operating at scale.

# **Overview & Audience Target**

This repository bridges the architectural gap between generic developer wrappers and deterministic, high-throughput enterprise AI systems. Modern applied AI engineering is primarily a systems engineering problem: distributed systems design, data flow orchestration, state boundaries, strict latency profiling, observability, and defensive failure isolation.

## **Prerequisites & Positioning**

* **Primary Target:** Experienced Backend Software Engineers, Staff/Principal IC Candidates, and Engineering Managers targeting senior technical leadership roles.  
* **Prerequisites:** Strong fundamentals in distributed backend architecture, concurrency patterns, relational/non-relational storage engines, and API contract design.  
* **Non-Requirements:** Zero calculus, manual backpropagation, or low-level CUDA optimization prerequisites. Mathematical constructs are treated through their operational properties (e.g., embedding geometric distance as indexing latency vs. recall trade-offs).

# **Repository Architecture & Core Directory Layout**

```
ai-for-software-engineers/
├── README.md
├── REVIEW_CHECKLIST.md
├── examples/
│   └── rag_and_tool_call_skeleton.py
├── part-01-mental-models-and-runtime/
│   ├── README.md
│   └── exercises/
├── part-02-embeddings-and-vector-spaces/
├── part-03-deterministic-retrieval-and-hybrid-search/
├── part-04-rag-pipelines-and-context-assembly/
├── part-05-agentic-execution-and-tool-calling/
├── part-06-model-context-protocol-deep-dive/
├── part-07-observability-evals-and-telemetry/
├── part-08-defensive-security-and-governance/
├── part-09-production-caching-and-edge-architectures/
└── part-10-distributed-inference-and-gpu-scheduling/
```

## **Module Index**

| Module | Core Technical Focus | Key Engineering Artifacts |
| :---- | :---- | :---- |
| **Part 1: Runtime Fundamentals & Mental Models** | Token streaming mechanics, deterministic temperature bounds, KV-cache dynamics, and state boundaries. | Client backpressure adapter, token overhead calculator. |
| **Part 2: Vector Spaces & Embedding Economics** | Dense vector geometries, cosine vs. dot-product performance, quantization (int8/scalar), indexing costs. | Dimensionality reduction demo, chunking latency benchmarks. |
| **Part 3: Deterministic Hybrid Search** | Combining BM25 sparse keyword indices with HNSW vector graphs; reciprocal rank fusion (RRF) algorithms. | Elastic/Postgres pgvector hybrid retrieval engine. |
| **Part 4: Production Context Assembly** | Window chunking, sliding-context aggregations, context deduplication, and context-window degradation. | Dynamic token-budget context builder, lost-in-the-middle mitigations. |
| **Part 5: Tool Calling & Structured Execution** | Constrained JSON decoding, Pydantic validation loops, deterministic fallbacks, self-healing retries. | Multi-tool schema router, JSON repair state-machine. |
| **Part 6: Model Context Protocol (MCP) In-Depth** | Client-Server-Gateway topology, STDIO/SSE transports, stateless request isolation, schema discovery. | Hardened MCP enterprise server with OAuth token propagation. |
| **Part 7: Evals, Guardrails & LLM Telemetry** | Deterministic ground-truth evals (RAGAS framework), OpenTelemetry tracing, hallucination tripwires. | OpenTelemetry trace hooks, automated synthetic eval test suite. |
| **Part 8: Defensive AI Security & Jailbreak Hardening** | Prompt injection sanitization, indirect vector poisoned context, PII redacting, egress filters. | Zero-trust input/output sanitizer middleware pipeline. |
| **Part 9: Production Caching & Dynamic Edge RAG** | Semantic vector caching, TTL cache hierarchies, exact prefix caching optimizations, CDN routing. | Redis-backed semantic similarity cache engine. |
| **Part 10: Multi-Engine Inference Orchestration** | Speculative decoding, dynamic model cascading (tiering 7B to 70B+), load balancing, and throughput optimization. | Multi-tier cost-optimizing model gateway with SLA-based fallback. |
| **Support: Verification & Starter Engines** | Complete verification runbook and production-ready tool calling/retrieval reference implementation. | `REVIEW_CHECKLIST.md` and `examples/rag_and_tool_call_skeleton.py`. |

# **Quickstart & Local Engineering Setup**

The local setup standardizes on Python 3.11+ using isolated virtual environments and standardized shell commands.

## **PowerShell Environment Setup**

l

# **Clone repository and change directory**

git clone https\://github.com/org/ai-for-software-engineers.git  
Set-Location \-Path .\\ai-for-software-engineers

# **Create virtual environment and activate**

python \-m venv .venv  
..venv\\Scripts\\Activate.ps1

# **Upgrade packaging tools and install core module dependencies**

python \-m pip install \--upgrade pip  
pip install \-r requirements.txt

# **Run the reference validation skeleton**

python .\\examples\\rag\_and\_tool\_call\_skeleton.py

````

### Git Validation Pipeline

```bash
# Verify branch alignment and pre-commit security triggers
git checkout -b feature/applied-eval-pipeline
pre-commit install
pre-commit run --all-files
````

## **Architectural Advisory: MCP Protocol Hardening**

When deploying implementations adhering to the Model Context Protocol (MCP) specification:

* **Stateless Request Model:** Adhere to the decoupled stateless execution lifecycle. MCP endpoints must not preserve state across distinct invocation scopes within shared transport processes.  
* **Enterprise Gateway Security:** All tools exposed over SSE or remote transports must implement strict OAuth token propagation, scoped least-privilege role boundaries, and upstream payload validation.  
* **Transport Metadata Hardening:** Sanitize headers, tracing contexts, and tool response metadata. Ensure non-ephemeral resource paths, host file system abstractions, and private cluster topologies are never leaked across MCP client interfaces.

# **Video & Audio Production Specifications**

Content creators utilizing this repository for technical video lessons, system design breakdowns, or internal tech talks must adhere to standardized educational engineering guidelines:

## **Delivery Pacing & Acoustics**

* **Target Velocity:** Maintain a measured pacing of **120 to 130 words per minute**. High-density backend system topics require intentional pauses following architectural decisions to avoid cognitive overload.  
* **Tone:** Authoritative, clear, pragmatic backend engineering register. Treat architectural trade-offs with nuance; avoid hype cycles and focus on operational realities.  
* **Chaptering Structure:** All video exports must maintain structured visual chapters:  
  * Problem Formulation (System constraints, failure symptoms, latency/cost cliffs)  
  * Architectural Mechanism (State topology, request flows, boundary diagrams)  
  * Code Walkthrough (Strict line-by-line inspection of runtime logic)  
  * Production Post-Mortem (Failure modes, security gotchas, cost implications)

# **Interview Story Mapping: Staff IC & EM Narratives**

This matrix demonstrates how repository failure labs map directly onto competencies evaluated in Senior/Staff IC System Design and Engineering Leadership interviews.

| Module Failure Lab | Staff/Principal IC System Design Narrative | Engineering Manager (EM) Leadership Narrative |
| :---- | :---- | :---- |
| **Part 4: Vector Index Drift & Context Degradation** | Redesigned RAG pipeline from naive dense similarity to hybrid sparse-dense reciprocal rank fusion with sliding token budget windows. Eliminated context stuffing degradation and lowered p99 latency from 4.2s to 850ms. | Identified engineering resource drain on custom retrieval work; established unified evaluation framework (RAGAS) driving 40% reduction in hallucination tickets across 3 feature teams. |
| **Part 5: Unbounded JSON Output Parsing Failures** | Replaced fragile prompt-based formatting with schema-constrained logit-level decoding and Pydantic validation fallback loops. Reduced tool-calling runtime exceptions from 14.8% to \<0.02%. | Led technical alignment across product and infrastructure to redefine API SLA guarantees; reduced on-call alert fatigue by 65% through deterministic fallback mechanisms. |
| **Part 6: Insecure Tool Boundary Exfiltration** | Hardened distributed MCP server topology using zero-trust token propagation and isolated tool sandboxes. Prevented prompt-injected data extraction across private enterprise databases. | Championed AI security and compliance guidelines across org units; established automated compliance testing within CI/CD pipelines, accelerating SOC2 audit readiness. |
| **Part 9: Cascading Token Cost Overruns** | Implemented tiered model cascading (routing 80% of low-complexity requests to sub-10B quantized models) backed by semantic vector caching. Reduced inferencing overhead by \$34k/month while holding CSAT stable. | Structured cross-functional ROI evaluation models for executive leadership, effectively balancing generative accuracy requirements against tight cloud infrastructure margins. |


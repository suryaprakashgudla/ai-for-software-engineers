# AI Engineering Notes for Software Engineers

A practical, open-source slide-and-notes series for experienced software engineers who want to understand modern AI internals—**LLMs, RAG, Tool Calling, MCP, Agents, Evals, and System Design**—without ML-researcher jargon.

## Part 0: Mental Reset (Before Slide 1)

* **You are not training models.** You are integrating a **probabilistic microservice** whose outputs need schemas, retries, caching, and evals—just like any flaky upstream dependency.
* **60-Second Glossary:**
  * **Weights / Parameters:** Learned numbers baked into the model during training.
  * **Inference:** Running a forward pass to generate output tokens.
  * **Token:** A sub-word chunk (~3–4 English characters on average).
  * **Context Window:** Active working memory (input + output tokens) for one request.
  * **TTFT:** Time to First Token (perceived responsiveness).
* **Optional Hands-On Setup:** Python 3.10+ (or Node.js) + one LLM API key (or a local model runner) to test 20-line snippets as you read.

## Roadmap (8 Core Parts + Optional Extensions)

| Module | Focus | Status |
| :--- | :--- | :--- |
| [part-01-llm-foundations](./part-01-llm-foundations/slides.md) | Probabilistic shift, Transformers, tokens, decoding | Ready |
| [part-02-embeddings-vector-search](./part-02-embeddings-vector-search/slides.md) | Vectors, similarity, ANN indexes vs. SQL | Ready |
| [part-03-prompting-structured-outputs](./part-03-prompting-structured-outputs/slides.md) | Context engineering, JSON schemas, instruction hierarchy | Ready |
| [part-04-rag-from-scratch](./part-04-rag-from-scratch/slides.md) | Chunking, hybrid search, reranking, grounding | Ready |
| [part-05-tool-calling-mcp](./part-05-tool-calling-mcp/slides.md) | Function calling, execution boundaries, MCP wiring | Ready |
| [part-06-agents-workflows](./part-06-agents-workflows/slides.md) | State machines, ReAct, routing, human-in-the-loop | Ready |
| [part-07-evals-observability-security](./part-07-evals-observability-security/slides.md) | Golden sets, LLM-as-a-judge, tracing, injection defense | Ready |
| [part-08-production-system-design](./part-08-production-system-design/slides.md) | Routing, caching, latency/cost budgets, architecture | Ready |

Optional future modules: `part-09-adaptation-lora-distillation` and `part-10-local-inference-multimodal`.

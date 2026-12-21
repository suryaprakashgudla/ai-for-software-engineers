# **Part 4: RAG From Scratch**

An engineering systems deep dive into building deterministic, low-latency, and grounded Retrieval-Augmented Generation architectures without machine learning abstraction layers.

# **System Architecture & Mental Model**

Retrieval-Augmented Generation (RAG) is not an algorithmic breakthrough inside the neural network; it is a distributed search pipeline feeding a text generation synthesis engine. For backend software engineers and engineering leaders, the single operational axiom is:

*Retrieval sets the ceiling on generation quality.*

If your retrieval tier drops the relevant snippet or injects corrupted context, no amount of prompt engineering, model temperature tuning, or zero-shot chain-of-thought formatting will produce an accurate answer. The LLM cannot synthesize facts it was never given.

```
[ User Query ]
      |
      +---> [ Ingestion Stream / Debezium CDC ] ---> [ Parse / Chunk / ACL Metadata ] ---> [ Dual Vector + BM25 Storage ]
      |
      v
[ Candidate Generation ]
      +---> Lexical Index (BM25 / Elastic / OpenSearch)  --> Top 50 Keys
      +---> Dense Vector Index (HNSW / Cosine Distance)  --> Top 50 Keys
      |
      v
[ Reciprocal Rank Fusion (RRF) ] --------------------------> Top 30 Unified Passages
      |
      v
[ Cross-Encoder Scoring (Tight Top-K) ] -------------------> Top 5 High-Precision Passages
      |
      v
[ Strict Context Framing + Grounding Contract ] -----------> LLM Generation Engine
      |
      v
[ Span-Level Citation Validator + Abstention Check ] ------> Synthesized Response + Source Attribution
```

# **Section 1: Ingestion & Freshness Pipelines**

Production RAG systems fail most frequently at the extraction and lifecycle boundary. Production documents are not clean static Markdown files; they are complex PDFs, messy Confluence spaces, dynamic Google Docs, and relational customer support records.

## **Document Parsing & Chunking Strategies**

* Content-Aware Boundary Detection: Never chunk by arbitrary character counts alone (e.g., raw 500 characters). This splits function signatures, markdown tables, and multi-sentence assertions across chunks. Parse by structural nodes: semantic headings, paragraph returns, or programming code blocks.  
* Overlap & Breadcrumb Propagation: When splitting an 8-page document, prepend parent document context (document title, top-level headings, breadcrumbs like `Platform > Security > AuthN`) to every downstream child chunk. Without this, a chunk reading "Set the timeout to 300s" lacks the context of which microservice it governs.  
* Token Budgeting: Enforce hard chunk boundaries measured in token limits, matching your cross-encoder's context length limits (typically 512 tokens), not characters.

## **Deduplication & Content Hashing**

* Chunk Hashing: Compute a SHA-256 hash over the normalized string of each chunk before running an embedding call.  
* Near-Duplicate Detection: Use MinHash LSH on raw text to identify repeated boilerplates (e.g., standardized company policy footers) that dilute retrieval scoring without adding net-new context.

## **Incremental Re-Indexing & Tombstoning**

Real-world architectures require a Change Data Capture (CDC) stream (e.g., Debezium pulling from Postgres or S3 event notifications) connected directly to your indexing workers.

* Mutable Documents: When an engineer modifies an internal wiki page, re-parsing the document creates updated chunks with brand new identifiers.  
* Tombstone Protocols: Stale chunk vectors must be explicitly pruned. Maintain a relational catalog mapping `document_id` to its active `list[chunk_ids]`. Upon receiving an update or delete event, write an explicit tombstone entry and execute hard or soft deletes across both the vector index and lexical engine.  
* Lazy vs. Eager Re-indexing: High-throughput ingestion queues must buffer chunk embedding writes into batch micro-tasks (e.g., 64-128 chunks per API batch call) while immediately issuing lexical deletes to prevent dirty reads.

## **Tenant Isolation & ACL Propagation**

Vectors in an embedding index have no inherent concept of security boundaries or multi-tenancy. Leaking internal salary documents or cross-organization client records via similarity search constitutes a major data breach.

* Pre-Filtering over Post-Filtering: Never perform a top-K semantic search over the entire corpus and filter by ACL afterwards. If the top 50 matches belong to inaccessible workspaces, post-filtering yields an empty result set (the "retrieval truncation anomaly").  
* Metadata Filter Encodings: Embed strict security tags directly into the index payload alongside the vector representation:

| Metadata Field | Type | Description | Index Engine Handling |
| :---- | :---- | :---- | :---- |
| `tenant_id` | UUID | Strict tenant boundary identifier | Term filter (Exact equality) |
| `read_acls` | Array\[String\] | User IDs and Group IDs permitted to read | Inverted set containment query |
| `lifecycle_status` | String | Document phase: `active`, `deprecated`, `draft` | Term filter (Boolean exclude) |
| `effective_date` | Timestamp | Temporal validity boundary | Numeric range query filter |

# **Section 2: Two-Stage Hybrid Retrieval**

Relying exclusively on dense vector similarity search creates significant operational blind spots. Dense models map queries into semantic space, which degrades when resolving exact match strings, unique alphanumeric identifiers, and specific technical error codes.

## **Vector Search vs. Lexical Search Trade-Offs**

* Dense Vector Retrieval (HNSW / Cosine / Dot Product): Excels at thematic, contextual, and cross-vocabulary queries (e.g., "how to terminate an application instance" matches "killing an orphaned process"). Completely degrades on queries like `ERR_SOCKET_TIMEOUT_0x82` or specific ticket IDs like `JIRA-8941`.  
* Lexical Search (BM25 / Lucene / OpenSearch): Excels at exact keywords, alphanumeric IDs, and rare tokens through inverted indexes. Degrades on synonym mapping and conceptual natural language queries.

## **Stage 1: Candidate Generation via Reciprocal Rank Fusion**

Query both an inverted index (BM25) and a vector index (HNSW) in parallel. Request \$N=50\$ candidates from each engine. Merge these disparate candidate lists using Reciprocal Rank Fusion (RRF), which evaluates the rank position rather than attempting to normalize uncalibrated raw scores:

\$\$RRF\_Score(d \\in D) \= \\sum\_{m \\in M} \\frac{1}{k \+ r\_m(d)}\$\$

Where \$M\$ is the set of retrieval systems (lexical and vector), \$r\_m(d)\$ is the 1-based rank of document \$d\$ in system \$m\$, and \$k\$ is a smoothing constant (standard engineering default: \$k \= 60\$).

## **Stage 2: Cross-Encoder Reranking**

Bi-encoders (standard vector embeddings) process query and document independently to allow fast geometric search. Cross-encoders process the query and passage simultaneously through full self-attention layers, capturing deep syntactic and contextual dependencies.

Because cross-encoders carry an order-of-magnitude higher compute latency, run them strictly as a Stage 2 filter:

* Feed the top 30 RRF unified candidates into a lightweight cross-encoder model.  
* Sort candidates strictly by cross-encoder logit scores.  
* Slice the top \$K\$ (e.g., \$K=3\$ to \$5\$) for injection into the final LLM synthesis prompt.

# **Section 3: Grounding, Citations & Hallucination Defense**

Synthesizing an answer without provable grounding leads to silent, confident hallucinations. You must enforce an explicit operational contract between the retrieval output and the generation engine.

## **Strict Prompt Framing & Abstention Mechanics**

The synthesis prompt must define strict boundary rules:

* Closed-Book Isolation: Force the model to act as a pure summarizer of the provided text blocks. Explicitly forbid leveraging internalized training weights for unknown facts.  
* Abstention Protocol: Supply an unambiguous breakout clause. If the provided context lacks sufficient factual support to answer the prompt, the model must output an exact, machine-readable sentinel token (e.g., `INSUFFICIENT_CONTEXT`) or state: "I cannot answer this question based on the provided documentation."  
* Discrepancy Flagging: Instruct the model to surface internal document conflicts. If Document A states "Port 8080" and Document B states "Port 8443", the generation step must explicitly state that the sources contradict one another rather than arbitrarily picking one.

## **Deterministic Span-Level Attribution**

Require citations down to the specific passage slice:

* Enforce unique identifier tags for each injected context chunk: `[doc_1]`, `[doc_2]`.  
* Output Schema: Mandate that every asserted statement within the generated markdown concludes with its exact supporting tag.  
* Post-Generation Validation: Programmatically parse the generation output via regex. Verify that every tagged citation exists in the retrieved set. Strip or flag citations pointing to non-existent context identifiers.

# **Section 4: Measuring RAG Pipelines Properly**

Evaluating a RAG pipeline by inspecting the final output string alone is an anti-pattern. If an answer is incorrect, you must isolate whether the retriever failed to surface the context or the generator failed to read it.

## **Retrieval Metrics (Golden Dataset)**

Curate an evaluation set of 100-500 canonical queries paired with ground-truth document chunk IDs.

* Recall@K: Did the ground-truth chunk appear anywhere within the retrieved top \$K\$ candidate list?  
* Mean Reciprocal Rank (MRR): How high up in the candidate list did the first correct chunk appear? If the correct chunk is consistently placed at rank 8 instead of rank 1, your cross-encoder or fusion weights require calibration.

## **Generation Synthesis Metrics**

Once retrieval recall is isolated, measure generation performance exclusively on instances where retrieval succeeded:

* Faithfulness (Groundedness): The proportion of factual claims in the generated response that can be directly mapped to statements in the retrieved context. Claims without source text count as hallucinations.  
* Answer Relevance: Does the generated response directly answer the user prompt without tangent drift or circular reasoning?

# **Failure Lab: Confident Hallucination From Outdated Runbooks**

## **The Incident Scenario**

An on-call Site Reliability Engineer is debugging a critical production database latency spike. They query the internal RAG support bot: "What are the steps to rollback the read-replica pool during high load?"

The bot immediately provides a five-step sequence with high confidence. The engineer executes the steps. Instead of draining connections gracefully, the read-replica instances are immediately hard-terminated, causing an outage across dependent customer services.

## **Root Cause Analysis**

* Vector Similarity Bias: The vector database contained two runbooks: `db-replica-management-v1.md` (written in 2021\) and `db-replica-management-v2.md` (written two months ago). The older runbook had extensive, repetitive technical explanations about load spikes that happened to align with the semantic embedding of the query better than the lean, modern runbook.  
* Missing Lifecycle Metadata Filtering: The vector index contained no metadata filters for document lifecycle status (`status: deprecated`).  
* Temporal Invisibility: The retrieval pipeline did not extract, index, or surface the `effective_date` or `updated_at` properties to the synthesis prompt.

## **Architectural Remediation**

* Step 1 (Hard Filtering): Add a mandatory boolean condition to all search queries: `filter: { status: { $ne: "deprecated" } }`.  
* Step 2 (Temporal Decay Boosting): In the lexical and vector candidate generation phase, apply an exponential decay function to documents based on their last updated timestamp:

\$\$Score\_{final} \= Score\_{retrieval} \\times e^{-\\lambda \\cdot \\Delta t}\$\$

* Step 3 (Explicit Prompt Date Surfacing): Inject timestamps directly into the context payload:

```
[Context Source: Runbook 142 | Updated: 2024-01-15 | Status: Production Active]
Steps for graceful drainage...
```

# **System Design Interview Drill**

## **The Prompt**

"Users state that your enterprise knowledge base bot frequently misses exact Jira ticket numbers, ignores code error signatures, and gives incorrect answers for documented HR policy exceptions. Where do you look first, and how do you resolve it?"

## **Recommended Answer Framework**

1. Triage Retrieval First: Never touch the LLM prompt, temperature, or model parameter sizes initially. Pull the query logs and run an immediate audit on the candidate generation phase. Check Recall@K. If the relevant ticket or HR policy document is missing from the retrieved top 10 chunks, the LLM is blameless.  
2. Address Lexical Token Failures:  
   * Identify that pure vector embeddings often map specific alphanumeric tokens (`JIRA-10492`, `0x80040111`) into generalized latent space, missing the exact match entirely.  
   * Introduce hybrid search: Implement an inverted BM25 index alongside the vector database and combine outputs using Reciprocal Rank Fusion (RRF).  
3. Evaluate Chunk Boundaries and Document Hierarchy:  
   * HR policy exceptions are often structured as nested bullet points under broader rules. If the chunking algorithm split the document strictly by token count, the exception was likely separated from its parent heading, making it un-retrievable contextually.  
   * Implement structural or parent-child chunking: Store small leaf chunks for retrieval matching, but return the parent section/block to the LLM for synthesis.  
4. Verify Metadata Pre-Filtering:  
   * Check if the missing policy exceptions reside in specific restricted HR directories or non-standard file types. Verify whether tenant ACL filters or directory paths are inadvertently dropping valid passages during candidate retrieval.

## Recommended Video References

- [Hybrid Search BM25 + HNSW Vector Embedding Search](https://www.youtube.com/watch?v=JD68akKty_s)
- [BM25 + Vector Search + RRF | RAG Full Course #11](https://www.youtube.com/watch?v=cWnK-x62p_4)

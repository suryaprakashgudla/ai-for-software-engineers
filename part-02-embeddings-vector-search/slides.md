# Part 2: Embeddings, Vectors & Semantic Search

> Goal: Understand how text becomes searchable coordinates—and how vector databases differ from SQL indexes.

---

## Slide 1: Why Keyword Search Falls Short

* **Exact match (`LIKE` / BM25)** looks for overlapping words.
* User searches: *"service keeps timing out under load"*
* Runbook says: *"mitigating upstream latency spikes and connection pool exhaustion"*
* **Zero shared keywords**, same operational meaning. Semantic search bridges this gap.

---

## Slide 2: What an Embedding Actually Is

```mermaid
flowchart LR
    T["Text Chunk"] --> M["Embedding Model"]
    M --> V["Fixed-Length Float Array<br/>e.g., 768 or 1536 dims"]
    V --> DB[("Vector Index")]
```

* Think of an embedding as a **lossy semantic hash**: similar meanings land near each other in high-dimensional space.
* **Critical rule:** You must use the **same embedding model** for both indexing (write time) and querying (read time). Mixing models makes distances meaningless.

---

## Slide 3: Measuring Closeness (Distance Metrics)

| Metric | What It Measures | Typical Use |
| :--- | :--- | :--- |
| **Cosine similarity** | Angle between two vectors (ignores length) | Default for text & RAG retrieval |
| **Dot product** | Angle x magnitude | Fast when vectors are already normalized |
| **Euclidean (L2)** | Straight-line distance | Cases where vector magnitude carries signal |

* High cosine similarity (closer to `1.0`) generally means the two passages discuss related concepts—not that one *answers* the other.

---

## Slide 4: SQL Indexes vs. Vector Indexes (ANN)

* **B-Tree (SQL):** Exact range/equality lookups (`WHERE user_id = 42`). Deterministic and exact.
* **Exact Vector Scan (Brute Force):** Compares query vector to *every* stored vector. Accurate, but slow at millions of rows.
* **ANN (Approximate Nearest Neighbor):** Trades a tiny bit of recall for sub-100ms latency.
  * **HNSW** (Hierarchical Navigable Small World): Graph-based; very fast, higher RAM usage.
  * **IVF** (Inverted File): Clusters vectors into buckets; searches only the closest buckets, lower memory footprint.

---

## Slide 5: Metadata Filtering (The Hybrid Necessity)

```mermaid
flowchart TB
    Q["User Query + Filters<br/>(tenant_id, date, role)"] --> Pre["Pre-filter / Post-filter<br/>by Metadata"]
    Pre --> ANN["ANN Vector Search"]
    ANN --> TopK["Top-K Relevant Chunks"]
```

* **Never skip metadata filters** in multi-tenant production apps—semantic similarity doesn't respect permissions or data freshness.
* **Pre-filtering** avoids leaking unauthorized docs and prevents empty result sets compared to naive post-filtering.

---

## Slide 6: Common Production Failure Modes

* **Embedding model upgrades:** Changing models requires a **full re-index** (plan for dual-index migrations like blue/green deployments).
* **Over-long chunks:** Stuffing 5 topics into 1 vector averages out the meaning into a vague "blur."
* **Exact identifier blindness:** Vector search is often bad at SKUs, error codes (`ERR_504_GW`), and UUIDs—pair it with keyword search (covered in Part 4: RAG).

---

## Slide 7: Speaker Notes & Interview Check

* **Question:** *"Why do vector databases usually rely on HNSW instead of standard B-Trees?"*
* **Strong answer:** B-Trees depend on a single linear sort order (1D). High-dimensional embeddings have no natural total ordering, so B-Trees can't efficiently prune neighbors. HNSW builds a multi-layer proximity graph to jump straight to nearby regions in logarithmic-like steps.

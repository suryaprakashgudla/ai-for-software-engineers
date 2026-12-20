# Pre-Commit Slide Review Checklist

Run this quick pass before committing a new module:

1. **No ML-jargon creep:** Can an experienced backend/distributed-systems engineer follow every slide without calculus or linear algebra?
2. **Concrete failure modes:** Does every pattern (RAG, vector search, agents, MCP) list at least one real way it breaks in production?
3. **Mermaid renders cleanly:** Paste the `.md` preview into GitHub (or VS Code) to confirm no broken node labels or quotes.
4. **Consistent glossary:** Reuse Part 1 terms (*tokens*, *context window*, *TTFT*, *embeddings*) rather than inventing synonyms.
5. **Interview-ready takeaway:** End each deck with 1–2 realistic senior/staff-level system design questions and concise answers.
6. **Freshness check:** Flag any fast-moving API/protocol details (especially MCP specs or SDK names) with a brief version/date note.

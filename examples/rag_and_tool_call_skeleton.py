"""Minimal reference skeleton for Parts 4–5 (RAG + Tool Calling boundaries).

Demonstrates:
1. Tenant/ACL-filtered retrieval stub (non-parametric memory).
2. Allowlisted, read-only tool dispatch with explicit schema checks.
3. Bounded fallback/abstention when evidence is missing.
"""

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class DocumentChunk:
    doc_id: str
    tenant_id: str
    text: str


CORPUS: list[DocumentChunk] = [
    DocumentChunk("rb-104", "tenant-a", "Restarting pool workers clears stuck sockets after 504s."),
    DocumentChunk("rb-209", "tenant-b", "Rotate API keys before modifying ingress timeouts."),
]


def retrieve_chunks(query: str, tenant_id: str, top_k: int = 3) -> list[DocumentChunk]:
    """Stub for metadata-filtered hybrid search (enforce ACLs before ranking)."""
    terms = {w.lower() for w in query.split() if len(w) > 3}
    scoped = [c for c in CORPUS if c.tenant_id == tenant_id]
    scored = sorted(
        scoped,
        key=lambda c: sum(1 for t in terms if t in c.text.lower()),
        reverse=True,
    )
    return [c for c in scored[:top_k] if any(t in c.text.lower() for t in terms)]


def _lookup_runbook(args: dict, tenant_id: str) -> dict:
    query = str(args.get("query", "")).strip()
    if not query:
        return {"error": "missing_query"}
    hits = retrieve_chunks(query=query, tenant_id=tenant_id)
    return {
        "citations": [{"doc_id": h.doc_id, "text": h.text} for h in hits],
        "abstain": len(hits) == 0,
    }


ALLOWED_TOOLS: dict[str, Callable[[dict, str], dict]] = {
    "lookup_runbook": _lookup_runbook,
}


def execute_tool_call(tool_name: str, arguments: dict, tenant_id: str) -> dict:
    """Runtime boundary: LLM proposes tool_name + arguments; code enforces auth."""
    handler = ALLOWED_TOOLS.get(tool_name)
    if handler is None:
        return {"error": f"tool_not_allowed:{tool_name}"}
    return handler(arguments, tenant_id)


if __name__ == "__main__":
    result = execute_tool_call(
        tool_name="lookup_runbook",
        arguments={"query": "504 sockets timeout"},
        tenant_id="tenant-a",
    )
    print(result)

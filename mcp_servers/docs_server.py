"""Lumen Notes documentation as an MCP tool (stdio). agentgateway starts it and is the only way in.

    python3 mcp_servers/docs_server.py      # normally started by agentgateway (deploy/agentgateway.yaml)

One tool, search_docs(query): the product pages under docs/product that share the most words with
the query, at most two, as plain text. Read-only; it never writes or reaches the network.
"""
from __future__ import annotations

import re
from pathlib import Path

from mcp.server.mcpserver import MCPServer  # mcp 2.x

DOCS = Path(__file__).resolve().parents[1] / "docs" / "product"
WORD = re.compile(r"[a-z0-9]+")
server = MCPServer("lumen-docs")


def _words(text: str) -> set[str]:
    return {w for w in WORD.findall(text.lower()) if len(w) > 2}


def search(query: str, limit: int = 2) -> list[tuple[str, str]]:
    """(file name, text) of the best-matching pages, best first; none when no word is shared."""
    wanted = _words(query)
    scored = []
    for page in sorted(DOCS.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        score = len(wanted & _words(text))
        if score:
            scored.append((score, page.name, text))
    scored.sort(key=lambda item: -item[0])
    return [(name, text) for _, name, text in scored[:limit]]


@server.tool()
def search_docs(query: str) -> str:
    """Search the Lumen Notes product documentation."""
    pages = search(query)
    if not pages:
        return "No documentation page matches."
    return "\n\n".join(f"[{name}]\n{text}" for name, text in pages)


if __name__ == "__main__":
    server.run()  # stdio

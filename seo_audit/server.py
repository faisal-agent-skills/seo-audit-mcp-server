"""MCP server exposing the SEO audit tools to AI agents.

Requires the MCP SDK:  pip install "mcp[cli]"
Run with:              python -m seo_audit.server
"""

from __future__ import annotations

from .audit import audit_html, audit_url

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        'The MCP SDK is not installed. Run: pip install "mcp[cli]"'
    ) from exc

mcp = FastMCP("seo-audit")


@mcp.tool()
def audit_url_tool(url: str) -> str:
    """Audit a live web page for technical SEO issues.

    Returns a 0-100 score and a checklist of passed/failed checks with
    plain-English fixes (title, meta description, headings, alt text,
    links, canonical, Open Graph, HTTPS, content length).
    """
    return audit_url(url).to_text()


@mcp.tool()
def audit_html_tool(html: str, url: str = "") -> str:
    """Audit raw HTML (e.g. a page that is not published yet)."""
    return audit_html(html, url=url).to_text()


# Friendly tool names for MCP clients
audit_url_tool.__name__ = "audit_url"
audit_html_tool.__name__ = "audit_html"


if __name__ == "__main__":
    mcp.run()

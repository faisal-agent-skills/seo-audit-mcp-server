# SEO Audit MCP Server

A free **SEO audit tool** that works two ways:

1. **MCP server** — let your AI agent (Claude Code, Codex, Cursor and other MCP clients) audit any web page and explain the fixes.
2. **Standalone CLI** — run a quick technical SEO check from your terminal, no AI needed.

It checks the things that actually affect rankings and clicks: title tag, meta description, headings structure, image alt text, internal/external links, word count, canonical tag, Open Graph tags and HTTPS — then gives a simple 0–100 score with plain-English fixes.

## Quick start (CLI)

```bash
git clone https://github.com/faisal-agent-skills/seo-audit-mcp-server.git
cd seo-audit-mcp-server

python -m seo_audit https://example.com
python -m seo_audit https://example.com --json
```

No dependencies for the CLI — pure Python 3.10+ standard library.

## Use as an MCP server

Install the MCP SDK, then register the server with your MCP client:

```bash
pip install "mcp[cli]"
```

```json
{
  "mcpServers": {
    "seo-audit": {
      "command": "python",
      "args": ["-m", "seo_audit.server"],
      "cwd": "/path/to/seo-audit-mcp-server"
    }
  }
}
```

Then ask your agent: *"Audit https://my-shop.com and tell me the 5 most important SEO fixes."*

### Tools exposed

| Tool | What it does |
|---|---|
| `audit_url` | Full audit of a live URL: score, checks, and fixes |
| `audit_html` | Audit raw HTML you paste in (useful before publishing a page) |

## Example output

```text
SEO score: 72/100  (https://example.com)
✓ Title tag present (38 characters)
✗ Meta description missing — add one under 155 characters to improve click-through
✓ Exactly one H1 heading
✗ 4 of 9 images missing alt text
✓ Canonical tag present
```

## Roadmap

- [ ] Broken-link checker
- [ ] Sitemap and robots.txt checks
- [ ] Core Web Vitals hints
- [ ] Multi-page site crawl with a summary report

## Support & custom work

If this tool helps your site rank better, consider sponsoring the project on GitHub. Want a full SEO audit report for your business website, or this tool customised for your agency? Open an issue.

## License

MIT — free for personal and commercial use. See [LICENSE](LICENSE).

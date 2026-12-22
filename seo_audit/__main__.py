"""CLI: python -m seo_audit https://example.com [--json]"""

from __future__ import annotations

import argparse
import json
import sys

from .audit import audit_url


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="seo-audit", description="Run a quick technical SEO audit."
    )
    parser.add_argument("url", help="Page URL to audit")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args(argv)

    try:
        result = audit_url(args.url)
    except Exception as exc:  # network, TLS, HTTP errors
        print(f"Could not audit {args.url}: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result.to_dict(), indent=2) if args.json else result.to_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

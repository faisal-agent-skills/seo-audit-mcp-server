"""Core SEO audit logic — standard library only."""

from __future__ import annotations

import re
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from urllib.parse import urlparse


@dataclass
class PageData:
    title: str = ""
    meta_description: str = ""
    canonical: str = ""
    og_title: str = ""
    h1_count: int = 0
    heading_count: int = 0
    images: int = 0
    images_missing_alt: int = 0
    internal_links: int = 0
    external_links: int = 0
    text_words: int = 0


class _Parser(HTMLParser):
    def __init__(self, base_host: str = "") -> None:
        super().__init__()
        self.data = PageData()
        self.base_host = base_host
        self._in_title = False
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag in {"script", "style", "noscript"}:
            self._skip_depth += 1
        elif tag == "meta":
            if attr.get("name", "").lower() == "description":
                self.data.meta_description = attr.get("content", "").strip()
            if attr.get("property", "").lower() == "og:title":
                self.data.og_title = attr.get("content", "").strip()
        elif tag == "link" and attr.get("rel", "").lower() == "canonical":
            self.data.canonical = attr.get("href", "").strip()
        elif re.fullmatch(r"h[1-6]", tag):
            self.data.heading_count += 1
            if tag == "h1":
                self.data.h1_count += 1
        elif tag == "img":
            self.data.images += 1
            if not attr.get("alt", "").strip():
                self.data.images_missing_alt += 1
        elif tag == "a" and attr.get("href"):
            href = attr["href"].strip()
            host = urlparse(href).netloc
            if href.startswith(("#", "mailto:", "tel:")):
                pass
            elif not host or host == self.base_host:
                self.data.internal_links += 1
            else:
                self.data.external_links += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, text):
        if self._in_title:
            self.data.title += text.strip()
        elif not self._skip_depth:
            self.data.text_words += len(text.split())


@dataclass
class Check:
    passed: bool
    message: str
    weight: int


@dataclass
class AuditResult:
    url: str
    score: int
    checks: list[Check] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "score": self.score,
            "checks": [
                {"passed": c.passed, "message": c.message} for c in self.checks
            ],
        }

    def to_text(self) -> str:
        lines = [f"SEO score: {self.score}/100  ({self.url})"]
        for check in self.checks:
            mark = "✓" if check.passed else "✗"
            lines.append(f"{mark} {check.message}")
        return "\n".join(lines)


def audit_html(html: str, url: str = "") -> AuditResult:
    """Audit raw HTML and return a scored result."""
    parser = _Parser(base_host=urlparse(url).netloc)
    parser.feed(html)
    d = parser.data
    checks: list[Check] = []

    def add(passed: bool, ok: str, fix: str, weight: int) -> None:
        checks.append(Check(passed, ok if passed else fix, weight))

    add(bool(d.title), f"Title tag present ({len(d.title)} characters)",
        "Title tag missing — add a descriptive title under 60 characters", 15)
    if d.title:
        add(len(d.title) <= 60, "Title length is search-friendly",
            f"Title is {len(d.title)} characters — shorten to under 60", 5)
    add(bool(d.meta_description),
        f"Meta description present ({len(d.meta_description)} characters)",
        "Meta description missing — add one under 155 characters to improve click-through", 15)
    if d.meta_description:
        add(len(d.meta_description) <= 155,
            "Meta description length is search-friendly",
            f"Meta description is {len(d.meta_description)} characters — shorten to under 155", 5)
    add(d.h1_count == 1, "Exactly one H1 heading",
        f"Found {d.h1_count} H1 headings — use exactly one", 10)
    add(d.heading_count >= 3, f"Good heading structure ({d.heading_count} headings)",
        "Few headings — break content into H2/H3 sections", 5)
    add(d.images_missing_alt == 0,
        f"All {d.images} images have alt text" if d.images else "No images to check",
        f"{d.images_missing_alt} of {d.images} images missing alt text", 10)
    add(bool(d.canonical), "Canonical tag present",
        "Canonical tag missing — add one to avoid duplicate-content issues", 5)
    add(bool(d.og_title), "Open Graph title present (good for social sharing)",
        "Open Graph tags missing — add og:title and og:description", 5)
    add(d.internal_links >= 3, f"{d.internal_links} internal links",
        f"Only {d.internal_links} internal links — link to related pages", 5)
    add(d.text_words >= 300, f"Substantial content ({d.text_words} words)",
        f"Thin content ({d.text_words} words) — aim for 300+ useful words", 10)
    if url:
        add(url.startswith("https://"), "Served over HTTPS",
            "Not HTTPS — install an SSL certificate", 10)

    total = sum(c.weight for c in checks)
    earned = sum(c.weight for c in checks if c.passed)
    score = round(100 * earned / total) if total else 0
    return AuditResult(url=url or "(pasted HTML)", score=score, checks=checks)


def audit_url(url: str) -> AuditResult:
    """Fetch a live URL and audit it."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    request = urllib.request.Request(
        url, headers={"User-Agent": "seo-audit-mcp-server/0.1"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")
    return audit_html(html, url=url)

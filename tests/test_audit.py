import unittest

from seo_audit.audit import audit_html

GOOD_HTML = """
<html><head>
<title>Best Budget Phones in Pakistan</title>
<meta name="description" content="Honest guide to the best budget phones with prices.">
<meta property="og:title" content="Best Budget Phones">
<link rel="canonical" href="https://example.com/phones">
</head><body>
<h1>Best Budget Phones</h1><h2>Top picks</h2><h2>Prices</h2>
<img src="a.jpg" alt="Phone front view">
<a href="/about">About</a><a href="/contact">Contact</a>
<a href="/blog">Blog</a>
<p>""" + ("useful buying advice " * 120) + """</p>
</body></html>
"""

BAD_HTML = "<html><body><p>hi</p><img src='x.jpg'></body></html>"


class AuditTests(unittest.TestCase):
    def test_good_page_scores_high(self):
        result = audit_html(GOOD_HTML, url="https://example.com/phones")
        self.assertGreaterEqual(result.score, 90)

    def test_bad_page_scores_low(self):
        result = audit_html(BAD_HTML, url="http://example.com")
        self.assertLess(result.score, 40)

    def test_missing_alt_is_flagged(self):
        result = audit_html(BAD_HTML)
        messages = " ".join(c.message for c in result.checks)
        self.assertIn("alt", messages)


if __name__ == "__main__":
    unittest.main()

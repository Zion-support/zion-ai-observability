import pathlib
import re
import unittest
from html.parser import HTMLParser

HTML = (pathlib.Path(__file__).resolve().parent / "index.html").read_text(encoding="utf-8")

class Guide(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.tags = []
        self.ids = []
        self.text = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        self.tags.append((tag, data))
        if tag == "a" and "href" in data:
            self.links.append(data["href"])
        if "id" in data:
            self.ids.append(data["id"])

    def handle_data(self, value):
        self.text.append(value)

DOC = Guide(HTML)
TEXT = " ".join(DOC.text)

class GuideChecks(unittest.TestCase):
    def test_planning_only(self):
        for phrase in ("planning guide, not a live observability dashboard", "No logs are collected", "no production system is accessed", "synthetic events first", "human-review criteria"):
            self.assertIn(phrase, TEXT)
        for phrase in ("See inside every", "with full context capture", "evaluations on every release and in production", "breakdowns in real time"):
            self.assertNotIn(phrase, TEXT)
        self.assertFalse(any(t in {"script", "form", "iframe"} for t, _ in DOC.tags))

    def test_example_and_denominator(self):
        self.assertEqual(12 / 8, 1.5)
        self.assertEqual(8 / 10 * 100, 80)
        self.assertIn("1.5 units per accepted draft (80% acceptance)", TEXT)
        self.assertIn("rejected drafts", TEXT)
        self.assertIn("retries or missing traces", TEXT)

    def test_navigation(self):
        self.assertIn("/en/zion-ai-observability/#task-example", DOC.links)
        self.assertIn("/en/discovery/#dq", DOC.links)
        self.assertIn("/en/services/", DOC.links)
        self.assertIn("/en/ai-governance-checklist/", DOC.links)
        for locale in ("pt", "es", "fr", "de"):
            self.assertIn(f"/{locale}/zion-ai-observability/", DOC.links)
        self.assertIn("/zion-app-network/app-selection-evidence-scorecard-2026.html", DOC.links)
        self.assertIn("/apps-network/#app-zion-ai-observability", DOC.links)
        self.assertFalse(any(re.match(r"(?i)\s*javascript:", href) for href in DOC.links))

    def test_structure(self):
        self.assertEqual(sum(t == "main" for t, _ in DOC.tags), 1)
        self.assertEqual(sum(t == "h1" for t, _ in DOC.tags), 1)
        self.assertEqual(len(DOC.ids), len(set(DOC.ids)))
        self.assertTrue(any(t == "html" and a.get("lang") == "en" for t, a in DOC.tags))
        self.assertTrue(any(t == "a" and a.get("aria-current") == "page" for t, a in DOC.tags))
        self.assertIn("a:focus-visible", HTML)

if __name__ == "__main__":
    unittest.main()

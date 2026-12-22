import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bridge  # noqa: E402


class SearchQualityTests(unittest.TestCase):
    def test_repeated_keyword_title_is_rejected(self):
        item = {
            "title": "tor tor tor tor tor tor tor",
            "snippet": "tor tor tor tor tor tor tor tor tor",
            "url": "http://exampleexampleexample.onion/",
        }
        self.assertTrue(bridge.is_low_quality_result(item, bridge.tokenize("tor privacy network")))

    def test_promotional_keyword_stuffing_is_rejected(self):
        item = {
            "title": "Looking for TOR? The TOR are here!",
            "snippet": "TOR TOR TOR TOR TOR TOR TOR TOR TOR TOR",
            "url": "http://exampleexampleexample.onion/",
        }
        self.assertTrue(bridge.is_low_quality_result(item, bridge.tokenize("tor privacy network")))

    def test_relevant_informative_result_is_kept(self):
        item = {
            "title": "Tor network privacy and anonymity explained",
            "snippet": "An overview of onion routing, relay nodes, circuits and how Tor protects metadata.",
            "url": "http://exampleexampleexample.onion/guide",
        }
        self.assertFalse(bridge.is_low_quality_result(item, bridge.tokenize("Tor network privacy")))

    def test_irrelevant_result_is_rejected(self):
        item = {
            "title": "Welcome to our forum",
            "snippet": "A general discussion forum with posts about unrelated topics and hobbies.",
            "url": "http://exampleexampleexample.onion/forum",
        }
        self.assertTrue(bridge.is_low_quality_result(item, bridge.tokenize("tor network privacy")))

    def test_repetitive_page_is_rejected(self):
        text = " ".join(["tor"] * 80 + ["welcome"] * 2)
        self.assertTrue(bridge.is_low_quality_page(text))

    def test_normal_prose_page_is_not_rejected(self):
        text = (
            "Tor routes internet traffic through a series of relays. Each relay knows only "
            "the previous and next hop. The browser also reduces tracking by isolating "
            "websites and limiting identifying information. HTTPS protects the connection "
            "between the exit relay and the destination when the site supports it. "
        ) * 3
        self.assertFalse(bridge.is_low_quality_page(text))


if __name__ == "__main__":
    unittest.main()

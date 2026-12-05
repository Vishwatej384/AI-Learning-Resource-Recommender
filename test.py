import io
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from recommender import rank_resources, rank_videos
from youtube_fetch import search_youtube


class RecommenderTests(unittest.TestCase):
    def test_ranks_relevant_titles_first(self):
        items = [("SQL basics", "a"), ("Python lists", "b"), ("Python basics", "c")]
        ranked = rank_videos("Python lists", items)
        self.assertEqual(ranked, [items[1], items[2]])

    def test_empty_or_unrelated_input(self):
        item = {"title": "Python", "url": "example"}
        for topic in ("", "   ", "???", "Monopoly"):
            with self.subTest(topic=topic):
                self.assertEqual(rank_resources(topic, [item]), [])

    def test_tags_help_match_learning_intent(self):
        item = {"title": "Getting started", "url": "example", "topics": "pandas"}
        self.assertEqual(rank_resources("pandas", [item])[0][0], item)

    def test_curated_results_survive_youtube_outage(self):
        app_file = Path(__file__).with_name("app.py")
        with patch.dict(os.environ, {"YOUTUBE_API_KEY": "outage-test-key"}), patch(
            "youtube_fetch.search_youtube", side_effect=OSError("service unavailable")
        ):
            app = AppTest.from_file(str(app_file)).run()
            app.text_input[0].set_value("Python data analysis")
            app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("pandas" in button.label for button in app.get("link_button")))
        self.assertIn("temporarily unavailable", app.warning[0].value)

    @patch("youtube_fetch.urlopen")
    def test_youtube_parses_and_deduplicates(self, open_url):
        video = {"id": {"videoId": "abc12345ABC"}, "snippet": {"title": "Lists &amp; tuples"}}
        invalid = {**video, "id": {"videoId": "invalid"}}
        open_url.return_value = io.BytesIO(json.dumps({"items": [video, video, invalid]}).encode())
        videos = search_youtube("Python lists", "test-key")
        self.assertEqual(len(videos), 1)
        self.assertEqual(videos[0]["title"], "Lists & tuples")
        self.assertIn("q=Python+lists+tutorial", open_url.call_args.args[0])
        self.assertEqual(open_url.call_args.kwargs["timeout"], 8)


    @patch("youtube_fetch.urlopen")
    def test_rejects_invalid_and_oversized_youtube_responses(self, open_url):
        for payload in (b'{"items":null}', b' ' * (512 * 1024 + 1)):
            with self.subTest(length=len(payload)):
                open_url.return_value = io.BytesIO(payload)
                with self.assertRaises(ValueError):
                    search_youtube("Python", "test-key")


if __name__ == "__main__":
    unittest.main()

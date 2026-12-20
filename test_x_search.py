import os
import unittest
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest


def page(*ids, cursor=None):
    result = Mock(status_code=200)
    result.json.return_value = {
        "tweets": [{"id": i, "text": i, "createdAt": "2026-01-01T00:00:00Z"} for i in ids],
        "has_next_page": bool(cursor), "next_cursor": cursor,
    }
    return result


class SearchTests(unittest.TestCase):
    def search(self, query, **keys):
        script = """
import runpy
import streamlit as st

app = runpy.run_path("streamlit_twitterapi_io_app.py")
if app["api_x"]:
    try:
        st.session_state.rows = app["fetch_x_cached"](
            app["api_x"], st.secrets["TEST_QUERY"], 3, app["x_provider"]
        ).to_dict("records")
    except RuntimeError:
        st.session_state.rows = "failed"
"""
        app = AppTest.from_string(script)
        app.secrets.update({"REQUIRE_LOGIN": "false", "TEST_QUERY": query, **keys})
        with patch.dict(os.environ, {}, clear=True), patch("dotenv.load_dotenv"):
            app.run(timeout=30)
        self.assertFalse(app.exception)
        return app.session_state["rows"] if "rows" in app.session_state else []

    @patch("requests.get")
    def test_bounded_pagination(self, get):
        get.side_effect = [page("a", cursor="next"), page("b", cursor="next")]
        rows = self.search("from:lab", BLIPBIRD_API_KEY="new", TWITTERAPI_IO_KEY="old")
        self.assertEqual([row["id"] for row in rows], ["a", "b"])
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args.kwargs["params"]["cursor"], "next")
        for call in get.call_args_list:
            self.assertEqual(call.args[0], "https://api.blipbird.com/twitter/tweet/advanced_search")
            self.assertEqual(call.kwargs["headers"], {"x-api-key": "new"})
            self.assertFalse(call.kwargs["allow_redirects"])

    @patch("requests.get")
    def test_cache_separates_providers_and_respects_limit(self, get):
        get.side_effect = [page("old"), page("1", "2", "3", "4")]
        self.assertEqual(self.search("news", TWITTERAPI_IO_KEY="same")[0]["id"], "old")
        rows = self.search("news", BLIPBIRD_API_KEY="same")
        self.assertEqual(len(rows), 3)
        self.assertTrue(get.call_args_list[0].args[0].startswith("https://api.twitterapi.io/"))
        self.assertTrue(get.call_args_list[1].args[0].startswith("https://api.blipbird.com/"))

    @patch("requests.get")
    def test_missing_key_and_failed_search(self, get):
        self.assertFalse(self.search("no-key"))
        get.assert_not_called()
        get.return_value.json.return_value = {"status": "error"}
        get.return_value.status_code = 200
        self.assertEqual(self.search("failed", BLIPBIRD_API_KEY="new", TWITTERAPI_IO_KEY="old"), "failed")
        get.assert_called_once()
        get.return_value = page("ok")
        self.assertEqual(self.search("failed", BLIPBIRD_API_KEY="new")[0]["id"], "ok")

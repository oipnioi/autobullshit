import unittest
from unittest.mock import MagicMock, patch

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

from src.search import llm  # noqa: E402


class TestLlmGeminiKeyHeader(unittest.TestCase):
    def test_call_gemini_uses_header_not_query_param(self):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "ok"}]}}]
        }

        with patch("src.search.llm.requests.post", return_value=mock_resp) as mock_post:
            out = llm._call_gemini("hello", "gemini-2.5-flash", "SECRET_KEY_123", 100, MagicMock())

        self.assertEqual(out, "ok")
        _, kwargs = mock_post.call_args
        self.assertEqual(kwargs["headers"].get("x-goog-api-key"), "SECRET_KEY_123")
        self.assertNotIn("key", kwargs.get("params") or {})


class TestLlmOpenAICompatibleAndParsing(unittest.TestCase):
    def test_normalize_base_url_preserves_existing_version_path(self):
        self.assertEqual(
            llm._normalize_base_url("https://generativelanguage.googleapis.com/v1beta/openai/"),
            "https://generativelanguage.googleapis.com/v1beta/openai",
        )
        self.assertEqual(
            llm._normalize_base_url("https://open.bigmodel.cn/api/paas/v4"),
            "https://open.bigmodel.cn/api/paas/v4",
        )
        self.assertEqual(
            llm._normalize_base_url("https://api.example.com"),
            "https://api.example.com/v1",
        )

    def test_generate_queries_fails_fast_when_openai_compatible_base_url_empty(self):
        logger = MagicMock()
        with patch("src.search.llm.requests.post") as mock_post:
            res = llm.generate_queries(
                5,
                "en-US",
                provider="openai-compatible",
                model="gpt-4o-mini",
                api_key="k",
                base_url="   ",
                logger=logger,
            )
        self.assertEqual(res, [])
        mock_post.assert_not_called()
        logger.assert_called()

    def test_parse_queries_handles_trailing_brackets(self):
        raw = 'Here you go:\n["python", "rust"]\n[note: extra]'
        self.assertEqual(llm._extract_queries(raw, 5), ["python", "rust"])

    def test_list_gemini_uses_header_not_query_param(self):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "models": [
                {
                    "name": "models/gemini-2.5-flash",
                    "supportedGenerationMethods": ["generateContent"],
                }
            ]
        }

        with patch("src.search.llm.requests.get", return_value=mock_resp) as mock_get:
            rows = llm._list_gemini("SECRET_KEY_123")

        self.assertEqual(len(rows), 1)
        _, kwargs = mock_get.call_args
        self.assertEqual(kwargs["headers"].get("x-goog-api-key"), "SECRET_KEY_123")
        self.assertNotIn("key", kwargs.get("params") or {})


class TestLlmOpenAICompatibleAndParsing(unittest.TestCase):
    def test_normalize_base_url_preserves_existing_version_path(self):
        self.assertEqual(
            llm._normalize_base_url("https://generativelanguage.googleapis.com/v1beta/openai/"),
            "https://generativelanguage.googleapis.com/v1beta/openai",
        )
        self.assertEqual(
            llm._normalize_base_url("https://open.bigmodel.cn/api/paas/v4"),
            "https://open.bigmodel.cn/api/paas/v4",
        )
        self.assertEqual(
            llm._normalize_base_url("https://api.example.com"),
            "https://api.example.com/v1",
        )

    def test_generate_queries_fails_fast_when_openai_compatible_base_url_empty(self):
        logger = MagicMock()
        with patch("src.search.llm.requests.post") as mock_post:
            res = llm.generate_queries(
                5,
                "en-US",
                provider="openai-compatible",
                model="gpt-4o-mini",
                api_key="k",
                base_url="   ",
                logger=logger,
            )
        self.assertEqual(res, [])
        mock_post.assert_not_called()
        logger.assert_called()

    def test_parse_queries_handles_trailing_brackets(self):
        raw = 'Here you go:\n["python", "rust"]\n[note: extra]'
        self.assertEqual(llm._extract_queries(raw, 5), ["python", "rust"])


if __name__ == "__main__":
    unittest.main()

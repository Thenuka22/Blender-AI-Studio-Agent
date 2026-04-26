import unittest

from server.ollama_planner import OllamaScenePlanner


class OllamaScenePlannerTests(unittest.TestCase):
    def test_normalizes_prefixed_ollama_model_name(self):
        planner = OllamaScenePlanner("ollama_chat/gemma3:4b")

        self.assertEqual(planner._normalize_model("ollama_chat/gemma3:4b"), "gemma3:4b")
        self.assertEqual(planner._normalize_model("gemma3:4b"), "gemma3:4b")

    def test_builds_local_chat_url(self):
        planner = OllamaScenePlanner("gemma3:4b", api_base="http://localhost:11434")

        self.assertEqual(planner._chat_url(), "http://localhost:11434/api/chat")

    def test_builds_cloud_chat_url_and_auth_header(self):
        planner = OllamaScenePlanner(
            "gpt-oss:120b",
            api_base="https://ollama.com/api",
            api_key="test-key",
        )

        self.assertEqual(planner._chat_url(), "https://ollama.com/api/chat")
        self.assertEqual(planner._headers()["Authorization"], "Bearer test-key")


if __name__ == "__main__":
    unittest.main()

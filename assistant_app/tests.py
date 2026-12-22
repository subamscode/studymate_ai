from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from .services import ollama_chat


class OllamaCloudTests(SimpleTestCase):
    @patch.dict("os.environ", {"OLLAMA_BASE_URL": "https://ollama.com", "OLLAMA_API_KEY": "test-key"}, clear=True)
    @patch("assistant_app.services.requests.post")
    def test_cloud_requests_use_bearer_auth(self, post):
        response = Mock()
        response.json.return_value = {"message": {"content": "Hello"}}
        post.return_value = response

        self.assertEqual(ollama_chat([{"role": "user", "content": "Hello"}]), "Hello")
        self.assertEqual(post.call_args.kwargs["headers"], {"Authorization": "Bearer test-key"})
        self.assertEqual(post.call_args.args[0], "https://ollama.com/api/chat")

    @patch.dict("os.environ", {"OLLAMA_BASE_URL": "https://ollama.com"}, clear=True)
    @patch("assistant_app.services.requests.post")
    def test_cloud_requests_require_an_api_key(self, post):
        with self.assertRaisesMessage(RuntimeError, "Set OLLAMA_API_KEY"):
            ollama_chat([])
        post.assert_not_called()

    @patch.dict("os.environ", {"OLLAMA_BASE_URL": "https://example.com/api", "OLLAMA_API_KEY": "test-key"}, clear=True)
    @patch("assistant_app.services.requests.post")
    def test_api_key_is_not_sent_to_other_hosts(self, post):
        with self.assertRaisesMessage(RuntimeError, "only be used with the HTTPS Ollama Cloud API"):
            ollama_chat([])
        post.assert_not_called()

    @patch.dict("os.environ", {"OLLAMA_BASE_URL": "http://localhost:11434"}, clear=True)
    @patch("assistant_app.services.requests.post")
    def test_local_requests_do_not_use_cloud_auth(self, post):
        response = Mock()
        response.json.return_value = {"message": {"content": "Hello"}}
        post.return_value = response

        self.assertEqual(ollama_chat([{"role": "user", "content": "Hello"}]), "Hello")
        self.assertEqual(post.call_args.kwargs["headers"], {})

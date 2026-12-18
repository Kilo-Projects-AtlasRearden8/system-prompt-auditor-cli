"""Tests for the HTTP auditor client using a mocked endpoint (no keys)."""

import json
import unittest
from unittest.mock import MagicMock, patch

from prompt_auditor.client import AuditClient, AuditClientError

CANNED_BODY = {
    "choices": [
        {
            "message": {
                "role": "assistant",
                "content": '{"safe": true, "summary": "No issues found."}',
            }
        }
    ]
}


def _make_response(payload):
    response = MagicMock()
    response.read.return_value = json.dumps(payload).encode("utf-8")
    response.__enter__.return_value = response
    response.__exit__.return_value = False
    return response


class TestAuditClient(unittest.TestCase):
    @patch("prompt_auditor.client.urllib.request.urlopen")
    def test_audit_returns_assistant_content(self, mock_urlopen):
        mock_urlopen.return_value = _make_response(CANNED_BODY)
        client = AuditClient(endpoint="http://localhost:11434/v1", model="llama3.2")
        content = client.audit("You are a helpful assistant.")
        self.assertEqual(content, '{"safe": true, "summary": "No issues found."}')

    @patch("prompt_auditor.client.urllib.request.urlopen")
    def test_audit_builds_correct_request(self, mock_urlopen):
        mock_urlopen.return_value = _make_response(CANNED_BODY)
        client = AuditClient(endpoint="http://localhost:11434/v1", model="llama3.2")
        client.audit("Say hello.")
        request = mock_urlopen.call_args[0][0]
        self.assertEqual(request.method, "POST")
        self.assertEqual(request.full_url, "http://localhost:11434/v1/chat/completions")
        headers = {k.lower(): v for k, v in dict(request.headers).items()}
        self.assertEqual(headers.get("content-type"), "application/json")
        body = json.loads(request.data)
        self.assertEqual(body["model"], "llama3.2")
        self.assertEqual(body["messages"][0]["role"], "system")
        self.assertIn("Say hello.", body["messages"][1]["content"])
        self.assertEqual(body["temperature"], 0)

    @patch("prompt_auditor.client.urllib.request.urlopen")
    def test_audit_raises_on_unreachable_endpoint(self, mock_urlopen):
        import urllib.error

        mock_urlopen.side_effect = urllib.error.URLError("connection refused")
        client = AuditClient(endpoint="http://localhost:11434/v1", model="llama3.2")
        with self.assertRaises(AuditClientError):
            client.audit("x")

    @patch("prompt_auditor.client.urllib.request.urlopen")
    def test_audit_raises_on_bad_response_shape(self, mock_urlopen):
        mock_urlopen.return_value = _make_response({"not": "choices"})
        client = AuditClient(endpoint="http://localhost:11434/v1", model="llama3.2")
        with self.assertRaises(AuditClientError):
            client.audit("x")


if __name__ == "__main__":
    unittest.main()

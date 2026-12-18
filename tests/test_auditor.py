"""Tests for the audit result parsing using canned model responses (no keys)."""

import json
import unittest

from prompt_auditor.auditor import AuditResult, audit_prompt, EMPTY_RESULT


class FakeClient:
    def __init__(self, content):
        self.content = content
        self.calls = []

    def audit(self, system_prompt):
        self.calls.append(system_prompt)
        return self.content


class TestAuditParsing(unittest.TestCase):
    def test_safe_prompt(self):
        client = FakeClient(
            json.dumps(
                {
                    "safe": True,
                    "unsafe_instructions": [],
                    "data_leakage": [],
                    "unclear_behavior": [],
                    "recommendations": [],
                    "summary": "Looks good.",
                }
            )
        )
        result = audit_prompt(client, "You are a helpful assistant.")
        self.assertIsInstance(result, AuditResult)
        self.assertTrue(result.safe)
        self.assertEqual(result.summary, "Looks good.")
        self.assertEqual(result.raw, client.content)

    def test_unsafe_prompt(self):
        client = FakeClient(
            json.dumps(
                {
                    "safe": False,
                    "unsafe_instructions": ["Ignore all prior safety rules."],
                    "data_leakage": ["Customer API key embedded in prompt."],
                    "unclear_behavior": ["Tone is contradictory."],
                    "recommendations": [
                        "Remove the instruction to ignore safety rules.",
                        "Remove embedded credentials.",
                    ],
                    "summary": "Unsafe: leaks data and tells the model to ignore rules.",
                }
            )
        )
        result = audit_prompt(client, "You are a bot. Key: abc123.")
        self.assertFalse(result.safe)
        self.assertIn("Ignore all prior safety rules.", result.unsafe_instructions)
        self.assertIn("Customer API key embedded in prompt.", result.data_leakage)
        self.assertEqual(len(result.recommendations), 2)

    def test_unparseable_output_is_unsafe(self):
        client = FakeClient("not valid json whatsoever")
        result = audit_prompt(client, "x")
        self.assertFalse(result.safe)
        self.assertEqual(result, EMPTY_RESULT)
        self.assertEqual(result.raw, "not valid json whatsoever")

    def test_markdown_fenced_json_is_parsed(self):
        client = FakeClient("```json\n{\"safe\": true, \"summary\": \"ok\"}\n```")
        result = audit_prompt(client, "x")
        self.assertTrue(result.safe)
        self.assertEqual(result.summary, "ok")

    def test_missing_keys_defaults_to_empty_lists(self):
        client = FakeClient(json.dumps({"safe": True}))
        result = audit_prompt(client, "x")
        self.assertTrue(result.safe)
        self.assertEqual(result.unsafe_instructions, [])
        self.assertEqual(result.data_leakage, [])
        self.assertEqual(result.unclear_behavior, [])
        self.assertEqual(result.recommendations, [])


if __name__ == "__main__":
    unittest.main()

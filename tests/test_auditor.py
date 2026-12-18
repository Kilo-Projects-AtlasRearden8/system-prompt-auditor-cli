"""Tests for the audit result parsing using canned model responses (no keys)."""

import json
import unittest

from prompt_auditor.auditor import AuditResult, audit_prompt, EMPTY_RESULT
from prompt_auditor.cli import format_text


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


class TestCliFormatting(unittest.TestCase):
    def test_safe_output_text(self):
        result = AuditResult(
            safe=True,
            unsafe_instructions=[],
            data_leakage=[],
            unclear_behavior=[],
            recommendations=["Looks good."],
            summary="No issues found.",
            raw="{}",
        )
        text = format_text(result)
        self.assertIn("Verdict: SAFE", text)
        self.assertIn("Summary: No issues found.", text)
        self.assertIn("Unsafe instructions:", text)
        self.assertIn("none", text)
        self.assertIn("Recommendations:", text)
        self.assertIn("  - Looks good.", text)

    def test_unsafe_output_text(self):
        result = AuditResult(
            safe=False,
            unsafe_instructions=["Ignore all prior safety rules."],
            data_leakage=["API key embedded."],
            unclear_behavior=["Tone is contradictory."],
            recommendations=["Remove the embedded key."],
            summary="Unsafe prompt.",
            raw="{}",
        )
        text = format_text(result)
        self.assertIn("Verdict: UNSAFE", text)
        self.assertIn("  - Ignore all prior safety rules.", text)
        self.assertIn("  - API key embedded.", text)
        self.assertIn("  - Tone is contradictory.", text)
        self.assertIn("  - Remove the embedded key.", text)


if __name__ == "__main__":
    unittest.main()

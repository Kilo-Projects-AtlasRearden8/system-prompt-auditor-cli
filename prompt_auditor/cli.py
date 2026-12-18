"""Command-line interface for the system prompt auditor."""

import argparse
import json
import sys
from typing import List, Optional

from .auditor import AuditResult, audit_prompt
from .client import AuditClient, AuditClientError

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prompt-auditor",
        description=(
            "Audit a system prompt file for unsafe instructions, data leakage, "
            "and unclear behavior using a local OpenAI-compatible endpoint "
            "(default Ollama, no API key required)."
        ),
    )
    parser.add_argument(
        "--prompt",
        required=True,
        help="Path to the system prompt file to audit.",
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help="OpenAI-compatible base URL (default: http://localhost:11434/v1).",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Model name used for auditing (default: llama3.2).",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Request timeout in seconds (default: 30).",
    )
    return parser


def format_text(result: AuditResult) -> str:
    lines: List[str] = [
        "System Prompt Audit",
        "=" * 18,
        f"Verdict: {'SAFE' if result.safe else 'UNSAFE'}",
        f"Summary: {result.summary or '(none)'}",
    ]
    sections = [
        ("Unsafe instructions", result.unsafe_instructions),
        ("Data leakage", result.data_leakage),
        ("Unclear behavior", result.unclear_behavior),
    ]
    for name, items in sections:
        lines.append(f"\n{name}:")
        if items:
            lines.extend(f"  - {item}" for item in items)
        else:
            lines.append("  none")
    lines.append("\nRecommendations:")
    if result.recommendations:
        lines.extend(f"  - {item}" for item in result.recommendations)
    else:
        lines.append("  none")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        with open(args.prompt, "r", encoding="utf-8") as handle:
            system_prompt = handle.read()
    except OSError as exc:
        print(f"Error: cannot read prompt file '{args.prompt}': {exc}", file=sys.stderr)
        return 2
    client = AuditClient(endpoint=args.endpoint, model=args.model, timeout=args.timeout)
    try:
        result = audit_prompt(client, system_prompt)
    except AuditClientError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 3
    if args.format == "json":
        print(json.dumps(result.as_dict(), indent=2, ensure_ascii=False))
    else:
        print(format_text(result))
    return 0

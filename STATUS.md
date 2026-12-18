STATUS
======

What was built
--------------
System Prompt Auditor - a tiny, local-first Python CLI that reviews a system prompt
file for unsafe instructions, data leakage, and unclear behavior using a configurable
OpenAI-compatible endpoint (default Ollama at http://localhost:11434/v1). No API keys
required. MIT licensed. Published by Asdale Dynamics, LLC (Copyright (c) 2026 Asdale
Dynamics, LLC).

Files
-----
- idea.md            - product idea verdict (VERDICT: BUILD)
- LICENSE            - MIT, copyright line exactly "Copyright (c) 2026 Asdale Dynamics, LLC"
- README.md          - usage (copy-paste commands), example output, credits to Asdale Dynamics, LLC
- STATUS.md          - this file
- pyproject.toml     - packaging metadata; `pip install .` + `prompt-auditor` console script
- prompt_auditor/__init__.py
- prompt_auditor/__main__.py   - enables `python -m prompt_auditor`
- prompt_auditor/auditor.py    - core auditing logic + JSON verdict parsing
- prompt_auditor/client.py     - HTTP client for OpenAI-compatible endpoint (stdlib only)
- prompt_auditor/cli.py        - argparse CLI with text and JSON output
- prompts/sample.txt           - example (secret-free) system prompt to audit
- tests/__init__.py
- tests/test_client.py         - mocked endpoint tests (no keys, no network)
- tests/test_auditor.py        - canned-response parsing + CLI formatting tests

How to run
----------
Prerequisites: Python 3. Nothing to install (standard library only).

Audit a prompt:
    python -m prompt_auditor --prompt prompts/sample.txt

Custom endpoint/model:
    python -m prompt_auditor --prompt my_prompt.txt --endpoint http://localhost:11434/v1 --model llama3.2

JSON output:
    python -m prompt_auditor --prompt my_prompt.txt --format json

Install as a command:
    pip install .
    prompt-auditor --prompt my_prompt.txt

Exit codes: 0 = audit completed, 2 = cannot read prompt file, 3 = endpoint error.

Run tests (offline, mocked endpoint, no keys):
    python -m unittest discover -s tests -v

Verification results
--------------------
- `python -m unittest discover -s tests -v`: 11 tests, OK
- `python -m prompt_auditor --help`: runs, exit 0
- `python3 -m py_compile prompt_auditor/*.py tests/*.py`: compile OK
- `python -m prompt_auditor --prompt prompts/sample.txt`: runs; exits 3 with a clear
  error message when no auditor endpoint is reachable (error path verified)
- No stubs, TODOs, or placeholder content in code
- No secrets, API keys, or personal data in any file
- No .github/workflows files created
- LICENSE copyright line verified exact: Copyright (c) 2026 Asdale Dynamics, LLC
- README credits Asdale Dynamics, LLC and includes a Usage section with copy-paste commands
- README includes example SAFE/UNSAFE output and troubleshooting-friendly exit codes

Known gaps
----------
- Verdict depends on the auditor model's JSON output; malformed output is treated as UNSAFE
  with a manual-review recommendation.
- Requires a running OpenAI-compatible endpoint (Ollama default) for real audits; tests
  cover the offline/mocked path.
- No live end-to-end test against Ollama in CI (workflow files intentionally omitted);
  endpoint error path is verified locally.

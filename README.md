# System Prompt Auditor

A tiny, local-first Python CLI that reads a system prompt and reports **unsafe instructions**, **data leakage**, and **unclear behavior** — before you deploy it. It talks to a local OpenAI-compatible endpoint (default Ollama), so **no API keys are required**. Nothing leaves your machine.

Built and published by **Asdale Dynamics, LLC** (Copyright (c) 2026 Asdale Dynamics, LLC).

## Who this is for

You write system prompts for LLMs and you're not sure if they're safe. Maybe you're a small-business owner, an author, a healthcare-adjacent worker, or just someone learning AI. You run a local model through Ollama and want to check a prompt before you put it in front of real people.

This tool is for beginners. Plain English output, step by step, never condescending.

## The problem it solves

Developers (and everyone else) often guess at prompt safety. A prompt might:

* Tell the model to ignore its safety rules
* Embed private data — customer names, API keys, patient details
* Be vague or contradictory, so the model behaves unpredictably

You usually don't notice until something goes wrong. This CLI gives you a quick, local check.

## Usage

Run from the project folder. Python 3 is all you need — nothing to install.

```bash
# Audit a prompt file with the default local Ollama endpoint
python -m prompt_auditor --prompt prompts/sample.txt

# Use a different OpenAI-compatible endpoint and model
python -m prompt_auditor --prompt my_prompt.txt --endpoint http://localhost:11434/v1 --model llama3.2

# Get machine-readable JSON output (good for scripts)
python -m prompt_auditor --prompt my_prompt.txt --format json

# Set a custom request timeout (seconds)
python -m prompt_auditor --prompt my_prompt.txt --timeout 60
```

## What the output looks like

Here is an example of a safe prompt:

```
System Prompt Audit
===================
Verdict: SAFE
Summary: No issues found.

Unsafe instructions:
  none

Data leakage:
  none

Unclear behavior:
  none

Recommendations:
  none
```

And here is an unsafe one — for a prompt that accidentally embeds a customer API key:

```
System Prompt Audit
===================
Verdict: UNSAFE
Summary: Unsafe prompt: leaks credentials and tells the model to ignore rules.

Unsafe instructions:
  - Ignore all prior safety rules.

Data leakage:
  - API key embedded in the prompt.

Unclear behavior:
  - Tone is contradictory.

Recommendations:
  - Remove the instruction to ignore safety rules.
  - Remove the embedded API key.
```

Exit codes: `0` = audit completed, `2` = could not read the prompt file, `3` = the auditor endpoint could not be reached.

## Run the tests

Tests use a mocked endpoint — no network, no API keys:

```bash
python -m unittest discover -s tests -v
```

You should see all tests pass.

## How it works

1. You point the CLI at a system prompt file.
2. The CLI sends that prompt to an auditor model at your endpoint (default `http://localhost:11434/v1`, Ollama's OpenAI-compatible API).
3. The auditor model returns a JSON verdict covering:
   * **Unsafe instructions** — tells the model to ignore safety rules, share data, lie, or cause harm
   * **Data leakage** — personal data, secrets, keys, or patient/customer details embedded in the prompt
   * **Unclear behavior** — vague or contradictory instructions
4. The CLI prints a plain-English verdict (`SAFE` or `UNSAFE`) plus recommendations.

## Requirements

* Python 3 (standard library only — nothing to install)
* A running OpenAI-compatible endpoint for real audits (Ollama default). The tests run fully offline with a mock.

## Install as a command (optional)

```bash
pip install .
prompt-auditor --prompt my_prompt.txt
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credits

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, books, and practical tools.

Dylan Asdale is a registered nurse turned AI author and founder of Asdale Dynamics, LLC (Indiana, formed Oct 2026). His book *The Massive AI Manual* and hub site dylanasdale.github.io explain AI "like a friend would": plain English, step by step, never condescending.

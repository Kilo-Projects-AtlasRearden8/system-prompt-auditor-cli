# System Prompt Auditor

A tiny, local-first Python CLI that reviews a system prompt for **unsafe instructions**, **data leakage**, and **unclear behavior** using a configurable OpenAI-compatible endpoint (default Ollama). No API keys required. Built and published by **Asdale Dynamics, LLC** (Copyright (c) 2026 Asdale Dynamics, LLC).

## Who this is for

Beginner AI users, small-business owners, authors, and healthcare-adjacent workers who run local LLMs via Ollama and want to check a system prompt before deploying it. Plain English output, step by step, never condescending.

## Usage

Run from the project folder (Python 3, standard library only - nothing to install):

```bash
# Audit a prompt file with the default local Ollama endpoint
python -m prompt_auditor --prompt prompts/sample.txt

# Use a different OpenAI-compatible endpoint and model
python -m prompt_auditor --prompt my_prompt.txt --endpoint http://localhost:11434/v1 --model llama3.2

# Get machine-readable JSON output
python -m prompt_auditor --prompt my_prompt.txt --format json

# Set a custom request timeout
python -m prompt_auditor --prompt my_prompt.txt --timeout 60
```

The CLI prints a verdict (`SAFE` or `UNSAFE`), a summary, and lists of unsafe instructions, data-leakage risks, unclear behaviors, and recommendations. It exits with code 0 when the audit completes, 2 if the prompt file cannot be read, and 3 if the auditor endpoint cannot be reached.

## Run the tests

Tests use a mocked endpoint - no network, no API keys:

```bash
python -m unittest discover -s tests -v
```

## How it works

`python -m prompt_auditor` reads your system prompt file, sends it to the auditor model at your endpoint (default `http://localhost:11434/v1`, i.e. Ollama's OpenAI-compatible API), and asks the model to return a JSON verdict covering:

* unsafe instructions (tells the model to ignore safety rules, share data, lie, or harm)
* data leakage (personal data, secrets, keys, patient/customer details embedded in the prompt)
* unclear behavior (vague or contradictory instructions)

## Requirements

* Python 3
* A running OpenAI-compatible endpoint (Ollama default) - or the tests run fully offline with a mock

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credits

Built by Asdale Dynamics, LLC - beginner-friendly AI education, books, and practical tools. Dylan Asdale is a registered nurse turned AI author and founder of Asdale Dynamics, LLC (Indiana, formed Oct 2026). More at dylanasdale.github.io.

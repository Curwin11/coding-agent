# coding-agent

A small, safe-by-default command-line coding helper. It can explain code, suggest fixes, and help debug using an OpenAI-compatible Chat Completions API. It only sends files you explicitly select, and it does not edit files or run shell commands.

## Requirements

- Python 3.10 or newer
- An API key for an OpenAI-compatible endpoint

No third-party Python packages are required.

## Setup

Set your API key in the environment (do not put it in source code):

```bash
# macOS/Linux
export OPENAI_API_KEY="your-api-key"

# PowerShell
$env:OPENAI_API_KEY = "your-api-key"
```

Optional configuration:

- `OPENAI_MODEL` — model name (defaults to `gpt-4o-mini`)
- `OPENAI_BASE_URL` — API base URL (defaults to `https://api.openai.com/v1/chat/completions`). For compatible services, set the base URL; `/chat/completions` is appended when needed.

## Run

Ask a question directly:

```bash
python agent.py "Explain this error and suggest a fix"
```

Include only the files you want to share with the model:

```bash
python agent.py --file src/app.py --file tests/test_app.py "Why is this test failing?"
```

Or pipe a longer prompt into the agent:

```bash
cat question.txt | python agent.py --file src/app.py
```

The agent returns suggestions in the terminal. Review them before applying; it does not modify your project or execute generated commands. Be mindful that selected file contents and your prompt are sent to the configured API provider.

## Current scope

This is a minimal first version: one question per run, optionally accompanied by explicitly selected text files. It does not yet have a web interface, persistent conversation history, or automatic repository scanning.

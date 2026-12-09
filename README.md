# coding-agent

A public command-line coding helper powered by an API key kept only on a private server. The server proxy forwards requests to an OpenAI-compatible provider while the CLI requires no API key.

## Requirements

- Python 3.10 or newer
- An API account and private server-key environment variable
- No third-party Python packages

## Public deployment

1. Deploy this repository to a service that provides HTTPS and environment variables (for example, a VM or application platform).
2. Set `OPENAI_API_KEY` only on the server.
3. Optionally set:
   - `OPENAI_MODEL` — provider model (default: `gpt-4o-mini`)
   - `OPENAI_BASE_URL` — provider base URL (default: `https://api.openai.com/v1/chat/completions`)
   - `PORT` — listen port (default: `8080`)
   - `RATE_LIMIT_PER_MINUTE` — requests per client IP (default: `20`)

Start the proxy:

```bash
export OPENAI_API_KEY="your-private-server-key"
python server.py
```

The public endpoints are:

- `POST /v1/chat/completions`
- `POST /` for convenience
- `GET /health`

Keep the provider key only on the server. Never set `OPENAI_API_KEY` on a public website or embed it in `agent.py`.

## Use the CLI

The public CLI sends prompts to the deployed proxy without an API key:

```bash
export OPENAI_BASE_URL="https://your-agent.example.com"
python agent.py "Explain this error and suggest a fix"
```

Include only the files you explicitly choose:

```bash
python agent.py --file src/app.py --file tests/test_app.py "Why is this test failing?"
```

Pipe a prompt:

```bash
cat question.txt | python agent.py --file src/app.py
```

To call a provider directly as a private user instead, set both variables:

```bash
export OPENAI_API_KEY="your-private-key"
export OPENAI_BASE_URL="https://api.openai.com/v1/chat/completions"
python agent.py "Review this code"
```

## Safety and deployment limits

- Selected file contents and prompts are sent to the deployed proxy and then to the configured provider.
- The proxy strips caller-supplied system messages and fixes the model used by server configuration.
- In-memory rate limiting resets when the server restarts and is not shared across multiple instances.
- For serious public use, deploy behind an HTTPS reverse proxy, enable distributed rate limiting, set provider spend limits, add bot protection, and monitor usage/logs.
- This CLI does not edit files or execute commands.

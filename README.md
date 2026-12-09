# coding-agent

A public command-line coding helper powered by an API key kept only on a private server. The server proxy forwards requests to an OpenAI-compatible provider while the CLI requires no API key.

## Requirements

- Python 3.10 or newer
- An API account and private server-key environment variable
- No third-party Python packages

## Deploy on Render

1. Open [Render's Blueprint page](https://dashboard.render.com/select-repo) and select this GitHub repository.
2. Render should detect `render.yaml` and create the `coding-agent` web service.
3. When prompted, enter `OPENAI_API_KEY` as a secret environment variable.
4. Keep the API key private. Do not commit it or place it in `render.yaml`.
5. Wait for the deployment to finish, then open:
   - `https://<your-service>.onrender.com/health`

Optional server variables:

- `OPENAI_MODEL` — provider model (default: `gpt-4o-mini`)
- `OPENAI_BASE_URL` — provider base URL (default: `https://api.openai.com/v1/chat/completions`)
- `RATE_LIMIT_PER_MINUTE` — requests per client IP (default: `20`)

Render supplies `PORT` automatically; do not set it manually.

## Use the CLI

The public CLI sends prompts to the deployed proxy without an API key:

```bash
export OPENAI_BASE_URL="https://<your-service>.onrender.com"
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

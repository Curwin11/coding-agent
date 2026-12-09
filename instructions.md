# Coding Agent Instructions

## Purpose

This repository contains a small Python coding assistant and an HTTP proxy for an OpenAI-compatible provider.

## Important Files

- `agent.py`: command-line coding assistant.
- `server.py`: public HTTP proxy for chat completion requests.
- `Dockerfile`: container image for the proxy server.
- `DOCKER.md`: Docker build and run instructions.
- `render.yaml`: Render deployment configuration.
- `prompts.md`: example prompts and usage guidance.

## Development Guidelines

- Do not add third-party dependencies unless necessary.
- Keep API keys and credentials out of source files and commits.
- Preserve the server's input validation and system-message protection.
- The CLI must not execute commands or modify files.
- Add only explicitly selected files as prompt context.

## Run Locally

Run the proxy server:

```bash
export OPENAI_API_KEY="your-private-key"
python server.py
```

Use the CLI against the local or deployed proxy:

```bash
export OPENAI_BASE_URL="http://localhost:8080"
python agent.py "Explain this error and suggest a fix"
```

## Docker

Build and run:

```bash
docker build -t coding-agent .
docker run --rm -p 8080:8080 -e OPENAI_API_KEY="your-private-key" coding-agent
```

## Validation

Before committing:

```bash
python -m compileall -q agent.py server.py
curl http://localhost:8080/health
```

## Safety

- Selected file contents and prompts are sent to the configured provider.
- Never place a provider key in `render.yaml`, Dockerfile, README, or source code.
- Treat provider responses as suggestions; verify changes before applying them.
- Public deployments should use HTTPS, provider spend limits, monitoring, and stronger distributed rate limiting.

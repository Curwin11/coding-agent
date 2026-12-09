

## Run with Docker

Build and run the proxy with Docker:

```bash
docker build -t coding-agent .
docker run --rm -p 8080:8080 \
  -e OPENAI_API_KEY="your-private-key" \
  coding-agent
```

Check the health endpoint:

```bash
curl http://localhost:8080/health
```

Optional environment variables:

- `OPENAI_MODEL` (default: `gpt-4o-mini`)
- `OPENAI_BASE_URL` (default: `https://api.openai.com/v1/chat/completions`)
- `RATE_LIMIT_PER_MINUTE` (default: `20`)

Keep `OPENAI_API_KEY` out of image files and shell history when possible. Pass it at runtime as shown above.

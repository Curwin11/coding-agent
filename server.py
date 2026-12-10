#!/usr/bin/env python3
"""Secure-by-default HTTP proxy for the coding agent."""

from __future__ import annotations

import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8080"))
PROVIDER_URL = os.environ.get(
    "OPENAI_BASE_URL", "https://api.openai.com/v1/chat/completions"
).rstrip("/")
PROVIDER_KEY = os.environ.get("OPENAI_API_KEY")
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
MAX_BODY_BYTES = 200_000
MAX_REQUESTS_PER_MINUTE = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "20"))
SYSTEM_PROMPT = """You are a practical coding assistant. Help users understand, debug, and improve code. Be accurate and concise. When debugging, explain the likely root cause before suggesting a fix. Do not claim to have run code or tests. The user must review and apply any suggested changes; you cannot edit files or execute commands."""

if not PROVIDER_URL.endswith("/chat/completions"):
    PROVIDER_URL += "/chat/completions"

requests_by_ip: dict[str, list[float]] = {}


def is_rate_limited(client_ip: str) -> bool:
    """Return whether a client has exceeded the rolling one-minute limit."""
    now = time.monotonic()
    timestamps = [value for value in requests_by_ip.get(client_ip, []) if now - value < 60]
    if len(timestamps) >= MAX_REQUESTS_PER_MINUTE:
        requests_by_ip[client_ip] = timestamps
        return True
    timestamps.append(now)
    requests_by_ip[client_ip] = timestamps
    return False


class Handler(BaseHTTPRequestHandler):
    """Handle health checks and public chat-completion requests."""

    server_version = "CodingAgentProxy/1.0"

    def send_json(self, status: int, payload: dict[str, Any]) -> None:
        """Send a JSON response with basic CORS support."""
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        """Answer CORS preflight requests."""
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:
        """Expose a simple unauthenticated health endpoint."""
        if self.path != "/health":
            self.send_json(404, {"error": "Not found"})
            return
        self.send_json(200, {"status": "ok"})

    def do_POST(self) -> None:
        """Validate a request and forward it to the configured provider."""
        if self.path not in ("/", "/chat/completions", "/v1/chat/completions"):
            self.send_json(404, {"error": "Not found"})
            return
        if not PROVIDER_KEY:
            self.send_json(500, {"error": "Server API key is not configured"})
            return

        client_ip = self.client_address[0]
        if is_rate_limited(client_ip):
            self.send_json(429, {"error": "Too many requests. Try again later."})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length <= 0:
            self.send_json(400, {"error": "Request body is required"})
            return
        if content_length > MAX_BODY_BYTES:
            self.send_json(413, {"error": "Request is too large"})
            return

        try:
            body = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "Invalid JSON"})
            return

        messages = body.get("messages") if isinstance(body, dict) else None
        if not isinstance(messages, list) or not messages:
            self.send_json(400, {"error": "messages must be a non-empty array"})
            return

        safe_messages: list[dict[str, str]] = []
        for message in messages:
            if not isinstance(message, dict):
                self.send_json(400, {"error": "Each message must be an object"})
                return
            role = message.get("role")
            content = message.get("content")
            if role not in ("system", "user", "assistant"):
                self.send_json(400, {"error": "Invalid message role"})
                return
            if not isinstance(content, str) or not content.strip():
                self.send_json(400, {"error": "Message content must be text"})
                return
            # Drop caller-provided system instructions so public users cannot
            # replace the proxy's safety and role policy.
            if role == "system":
                continue
            safe_messages.append({"role": role, "content": content[:180_000]})

        if not safe_messages:
            self.send_json(400, {"error": "At least one user or assistant message is required"})
            return

        payload = {
            "model": MODEL,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *safe_messages],
        }
        request = Request(
            PROVIDER_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {PROVIDER_KEY}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=60) as response:
                provider_body = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:2000]
            self.send_json(error.code, {"error": f"Provider returned HTTP {error.code}", "detail": detail})
            return
        except (URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as error:
            self.send_json(502, {"error": f"Could not reach the provider: {error}"})
            return

        body = json.dumps(provider_body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        """Keep routine proxy logging concise."""
        print(f"{self.address_string()} - {format % args}")


def main() -> None:
    """Start the public proxy server."""
    if not PROVIDER_KEY:
        raise RuntimeError("Set OPENAI_API_KEY in the server environment.")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Coding agent proxy listening on http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()

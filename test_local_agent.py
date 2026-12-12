import asyncio
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
import sys
import threading
import requests
from google.antigravity import Agent, LocalOpenAIAgentConfig


def start_auth_proxy(upstream: str, api_key: str) -> ThreadingHTTPServer:
    """Tiny local HTTP shim that injects Bearer auth for LocalOpenAIAgentConfig."""

    class Handler(BaseHTTPRequestHandler):
        def _forward(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length) if length > 0 else None
            headers = {
                k: v
                for k, v in self.headers.items()
                if k.lower() not in ("host", "content-length", "authorization")
            }
            headers["Authorization"] = f"Bearer {api_key}"
            resp = requests.request(
                method=self.command,
                url=f"{upstream.rstrip('/')}{self.path}",
                headers=headers,
                data=body,
                stream=True,
                timeout=120,
            )
            self.send_response(resp.status_code)
            for k, v in resp.headers.items():
                if k.lower() not in ("transfer-encoding", "connection", "content-encoding"):
                    self.send_header(k, v)
            self.end_headers()
            for chunk in resp.iter_content(chunk_size=None):
                if chunk:
                    self.wfile.write(chunk)
                    self.wfile.flush()

        do_GET = _forward
        do_POST = _forward

        def log_message(self, format: str, *args: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


async def main() -> None:
    model = os.environ.get("LOCAL_MODEL", "gpt-5.6-terra")
    upstream = os.environ.get("LOCAL_UPSTREAM", "http://localhost:64134")
    api_key = os.environ.get("LOCAL_API_KEY", "")
    if not api_key:
        raise SystemExit("Set LOCAL_API_KEY in environment before running.")

    proxy = start_auth_proxy(upstream, api_key)
    port = proxy.server_address[1]
    base_url = f"http://127.0.0.1:{port}/v1"
    print(f"Testing LocalOpenAIAgentConfig(model={model!r}, base_url={base_url!r} -> {upstream})")

    try:
        config = LocalOpenAIAgentConfig(
            model=model,
            base_url=base_url,
        ).lightweight()

        async with Agent(config) as agent:
            response = await agent.chat("Reply with exactly: HELLO_LOCAL_EXECUTOR")
            async for token in response:
                sys.stdout.write(token)
                sys.stdout.flush()
            print()
    finally:
        proxy.shutdown()


if __name__ == "__main__":
    asyncio.run(main())

import os
import requests
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("local-codex")

BASE_URL = os.environ.get("LOCAL_BASE_URL", "http://localhost:64134/v1").rstrip("/")
DEFAULT_MODEL = os.environ.get("LOCAL_MODEL", "gpt-5.6-terra")


@mcp.tool()
def ask_local_codex(prompt: str, model: str = DEFAULT_MODEL, system: str = "") -> str:
    """Send a prompt to the local OpenAI-compatible API service."""
    api_key = os.environ.get("LOCAL_API_KEY", "")
    if not api_key:
        return "Error: LOCAL_API_KEY is not set."

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    resp = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": model, "messages": messages},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

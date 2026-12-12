# local-codex-mcp

Minimal MCP server that forwards prompts to a local OpenAI-compatible endpoint (e.g. `http://localhost:64134/v1`).

## Antigravity `mcp_config.json`

```json
{
  "mcpServers": {
    "local-codex": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/pnthuc/local-codex-mcp",
        "local-codex-mcp"
      ],
      "env": {
        "LOCAL_API_KEY": "<YOUR_API_KEY>",
        "LOCAL_BASE_URL": "http://localhost:64134/v1",
        "LOCAL_MODEL": "gpt-5.6-terra"
      }
    }
  }
}
```

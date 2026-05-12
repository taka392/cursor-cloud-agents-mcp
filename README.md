# cursor-cloud-agents-mcp

[MCP](https://modelcontextprotocol.io/) server for the **[Cursor Cloud Agents API v1](https://cursor.com/docs/cloud-agent/api/endpoints)** (`https://api.cursor.com`). Create/list cloud agents, runs, artifacts, and cancel work from Cursor or Claude Desktop.

Authentication is **HTTP Basic** with the API key as username and an empty password (same as official `curl -u KEY:` examples). Keys are created from [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations) (or service accounts for teams).

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `CURSOR_API_KEY` | yes | Cloud Agents / Integrations API key (`crsr_...`). |
| `CURSOR_API_BASE` | no | Default `https://api.cursor.com`. |

## Tools

| Tool | API |
|------|-----|
| `verify` | `GET /v1/me` |
| `list_models` | `GET /v1/models` |
| `list_repositories` | `GET /v1/repositories` (strict rate limits; slow) |
| `list_agents` | `GET /v1/agents` |
| `get_agent` | `GET /v1/agents/{id}` |
| `create_agent` | `POST /v1/agents` |
| `create_run` | `POST /v1/agents/{id}/runs` |
| `list_runs` | `GET /v1/agents/{id}/runs` |
| `get_run` | `GET /v1/agents/{id}/runs/{runId}` |
| `cancel_run` | `POST .../cancel` |
| `list_artifacts` | `GET /v1/agents/{id}/artifacts` |
| `get_artifact_download_url` | `GET .../artifacts/download` |
| `archive_agent` / `unarchive_agent` | `POST .../archive` / `unarchive` |
| `delete_agent` | `DELETE /v1/agents/{id}` |

SSE **stream** endpoint is not exposed as an MCP tool (poll `get_run` instead). OpenAPI: [cloud-agents-openapi.yaml](https://cursor.com/docs-static/cloud-agents-openapi.yaml).

## Local install & check

```bash
cd cursor-cloud-agents-mcp
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
export CURSOR_API_KEY="crsr_..."
python -m cursor_cloud_agents_mcp.check
```

Run MCP stdio server:

```bash
cursor-cloud-agents-mcp
```

## Cursor (`mcp.json`)

Local install: see `examples/cursor_mcp_config.example.json`.

`uvx` from Git (after the repo is published): `examples/cursor_mcp_config.uvx.example.json`.

## Notes

- API is **beta**; shapes may change.
- `create_agent` spins up real cloud work and may consume quota; use deliberately.
- Do not commit real API keys; use MCP `env` only.

## License

MIT

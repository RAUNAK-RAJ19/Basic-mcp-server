# Nexus MCP

A modular, security-conscious Model Context Protocol (MCP) server for developer and data workflows, built with the official Python MCP SDK v2.

> **Status:** Portfolio-ready foundation / active development. Review the security notes before exposing it to untrusted networks.

## Features

### MCP capabilities
- Tools, resources, URI-addressable resources, and reusable prompts
- stdio for local MCP hosts
- Streamable HTTP for remote-capable deployments
- Official MCP Python SDK v2 (`MCPServer`)

### Included tool modules
| Module | Tools |
|---|---|
| Filesystem | `workspace_list`, `workspace_read_file`, `workspace_write_file`, `workspace_search` |
| System | `system_information`, `workspace_summary` |
| Git | `git_status`, `git_recent_commits`, `git_diff` |
| Data Science | `csv_profile`, `csv_numeric_summary`, `automated_eda`, `correlation_analysis`, `detect_dataset_outliers`, `clean_dataset` (Pandas extra) |
| Web | `fetch_public_text` (opt-in, HTTPS only) |

### Data Science architecture

The data-science implementation is separated into reusable service modules:

- `services/data_science/io.py` — workspace-scoped CSV loading and size checks
- `profiling.py` — profile and automated EDA
- `correlation.py` — Pearson, Spearman and Kendall correlation
- `outliers.py` — IQR and Z-score outlier flags
- `cleaning.py` — in-memory missing-value and duplicate handling
- `tools/data_science.py` — thin MCP tool adapters

Cleaning tools return a preview and summary only. They never overwrite the source CSV.
Outlier detection flags observations for review; it does not automatically delete them.

### Resources
- `nexus://server/info`
- `nexus://workspace/guide`

### Prompts
- `code_review`
- `dataset_analysis`

## Requirements

- Python 3.15+
- Git installed for Git tools
- Node.js/npm available if you use `mcp dev` (Inspector is launched through `npx`)

## Quick start (Windows PowerShell)

```powershell
git clone https://github.com/YOUR_USERNAME/nexus-mcp.git
cd nexus-mcp

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -e ".[dev,data]"

Copy-Item .env.example .env
```

Edit `.env` if needed. The default workspace is `./workspace`.

## Run with MCP Inspector

```powershell
mcp dev server.py
```

Open the Inspector URL printed in the terminal. Connect to the `server.py` process and inspect Tools, Resources, and Prompts.

## Connect to VS Code

Add this to your project's `.vscode/mcp.json` (replace the path with the absolute path to your `server.py`):

```json
{
  "servers": {
    "nexus": {
      "type": "stdio",
      "command": "C:/path/to/nexus-mcp/.venv/Scripts/python.exe",
      "args": ["C:/path/to/nexus-mcp/server.py"]
    }
  }
}
```

Then use **MCP: List Servers** in VS Code, start `nexus`, and open Copilot Chat in Agent mode.

## Run over Streamable HTTP

For local development only:

```powershell
$env:NEXUS_HTTP_HOST = "127.0.0.1"
$env:NEXUS_HTTP_PORT = "8000"
python -m nexus_mcp --transport streamable-http
```

MCP endpoint: `http://127.0.0.1:8000/mcp`

Do not bind to `0.0.0.0` or expose this endpoint publicly until authentication, TLS, network controls, and deployment hardening are configured.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `NEXUS_NAME` | `Nexus MCP` | Server display name |
| `NEXUS_VERSION` | `0.1.0` | Server version |
| `NEXUS_WORKSPACE` | `./workspace` | Root allowed for file tools |
| `NEXUS_LOG_LEVEL` | `INFO` | Logging level |
| `NEXUS_HTTP_HOST` | `127.0.0.1` | HTTP bind address |
| `NEXUS_HTTP_PORT` | `8000` | HTTP port |
| `NEXUS_MAX_FILE_BYTES` | `2000000` | Maximum text/CSV file size |
| `NEXUS_ALLOW_FILE_WRITES` | `false` | Explicitly enable file writes |
| `NEXUS_ALLOW_HTTP_FETCH` | `false` | Explicitly enable public HTTPS fetch |

## Security model

- File tools resolve paths and reject traversal outside the configured workspace.
- File writes are disabled by default.
- Web fetching is disabled by default, HTTPS-only, rejects non-global resolved IPs, and does not follow redirects.
- Git tools use fixed read-only subcommands, argument arrays, timeouts, and `shell=False`.
- No arbitrary shell/terminal execution is exposed.
- Environment variables and secrets are not returned by system-information tools.
- HTTP mode binds to localhost by default.

**Important limitations:** This is a strong local-development/portfolio foundation, not a security-audited public multi-tenant service. DNS rebinding, proxy behavior, outbound network policy, authentication/authorization, TLS, resource limits, and host-level isolation require additional deployment controls before internet exposure. Never enable file writes or network fetching for untrusted clients without reviewing the threat model.

## Tests and quality

```powershell
pytest
ruff check .
```

## Example dataset

Copy the included sample:

```powershell
Copy-Item examples/sample.csv workspace/sample.csv
```

Then call `csv_profile` with `path="sample.csv"`.

## Roadmap

- [x] Modular MCP server core
- [x] stdio and Streamable HTTP transports
- [x] Filesystem, system, Git and data tools
- [x] Resources and prompts
- [x] Configuration and safe defaults
- [x] Tests and Docker starter
- [ ] OAuth / authorization for remote clients
- [ ] PostgreSQL adapter with read-only roles
- [ ] GitHub API integration with fine-grained token scopes
- [ ] OpenTelemetry metrics and tracing
- [ ] CI workflow, release automation and signed builds
- [ ] More comprehensive integration and security tests

## License

MIT

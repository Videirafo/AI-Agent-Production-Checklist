# Safe Agent API — first-run guide (English)

The demo uses simulated tools and requires no LLM, API key, external database or .env file. The first build/install needs internet access to download Python/Docker dependencies.

## 1. Choose a local setup

Prerequisites: Git and either Docker with Compose v2, or Python 3.12+ (CI uses 3.12). VS Code is optional.

```bash
git clone https://github.com/Videirafo/AI-Agent-Production-Checklist.git
cd AI-Agent-Production-Checklist/examples/safe-agent-api
```

### Docker Compose

Start Docker Desktop or your Docker Engine, then check:

```bash
docker version
docker compose version
docker compose up --build
```

Compose publishes port 8000 only on the Docker host's IPv4 loopback address (127.0.0.1). Keep that terminal open. First builds may take a few minutes. Use another terminal for verification. If Docker is unavailable, use the Python option below instead.

### Python without Docker

Linux/macOS (from the example directory):

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest -q
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Windows PowerShell (from the example directory):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

If your installed Python is newer, substitute its executable or launcher version. Calling the venv interpreter directly avoids shell activation and PowerShell execution-policy changes. Leave the server running.

## 2. Verify the running service

Open these addresses in your browser:

- http://127.0.0.1:8000/ — Safe Agent Playground
- http://127.0.0.1:8000/health — HTTP 200, JSON with status ok, service safe-agent-api and a version
- http://127.0.0.1:8000/docs — Swagger UI (its assets can require internet)
- http://127.0.0.1:8000/openapi.json — HTTP 200, OpenAPI JSON

In a second terminal from the example directory, run the live HTTP smoke check with Python 3.12+ (not needed to run the Docker service):

```bash
python3.12 scripts/smoke_http.py
```

On Windows use `py -3.12 scripts/smoke_http.py`. For native installs, run `.venv/bin/python scripts/smoke_http.py` on Linux/macOS or `.\.venv\Scripts\python.exe scripts/smoke_http.py` on Windows. The checker uses only the Python standard library and returns a nonzero exit code on failure. It checks the HTTP responses, not browser rendering. Pytest uses in-process ASGI tests; passing those tests alone does not prove a running HTTP listener or a Docker container works.

## 3. Troubleshooting and stopping

| Symptom | What to try |
|---|---|
| Docker command missing or daemon unavailable | Start Docker or use the Python fallback. |
| Compose command missing | Install/enable Docker Compose v2, or use Python. |
| Port 8000 is already in use | Stop the process you own that is using it; for native setup another port is possible, with matching browser URLs and `--port` on the smoke checker. |
| Module not found | Confirm you are in the example directory and installed dependencies with the same venv interpreter. |
| Swagger page blank | Check `/openapi.json`; browser asset loading can fail without internet. |
| Container exits | Run `docker compose ps` and `docker compose logs --tail=50`; sanitize any output before sharing. |

Stop the foreground server with Ctrl+C. For Docker, then run `docker compose down` in the same directory to remove the demo containers and network.

## 4. Report your experience

Post a report in [issue #17](https://github.com/Videirafo/AI-Agent-Production-Checklist/issues/17). Include your OS, Git commit (`git rev-parse HEAD`), Docker/Compose or Python version, route used, startup result, HTTP results, browser result if tested, and the first confusing step. Distinguish untested checks from failures. Do not include secrets, private IPs, .env contents or sensitive logs. Independent feedback is welcome even if setup stops early.

[Português e detalhes técnicos](README.md)

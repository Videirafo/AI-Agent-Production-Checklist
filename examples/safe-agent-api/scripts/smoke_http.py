"""Check the running demo over real loopback HTTP, without extra dependencies."""
import argparse
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

OPENER = build_opener(ProxyHandler({}))


def get(port, path):
    with OPENER.open(f"http://127.0.0.1:{port}{path}", timeout=3) as response:
        if response.status != 200:
            raise RuntimeError(f"{path}: expected HTTP 200, got {response.status}")
        return response.headers.get_content_type(), response.read().decode("utf-8")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def verify(port, process=None):
    deadline = time.monotonic() + 45
    while True:
        if process is not None and process.poll() is not None:
            raise RuntimeError(f"Native server exited with code {process.returncode}")
        try:
            kind, body = get(port, "/health")
            break
        except (URLError, TimeoutError, ConnectionError) as exc:
            if time.monotonic() >= deadline:
                raise RuntimeError("Service did not become reachable within 45 seconds") from exc
            time.sleep(1)
    health = json.loads(body)
    require(kind == "application/json" and health.get("status") == "ok"
            and health.get("service") == "safe-agent-api" and health.get("version"),
            "Unexpected /health response")
    print("PASS /health: HTTP 200, expected service and status")
    kind, body = get(port, "/docs")
    require(kind == "text/html" and "swagger-ui" in body.lower(), "Unexpected /docs HTML")
    print("PASS /docs: HTTP 200, Swagger HTML (not browser rendering)")
    kind, body = get(port, "/openapi.json")
    schema = json.loads(body)
    require(kind == "application/json" and schema.get("info", {}).get("title") == "Safe Agent API"
            and "/health" in schema.get("paths", {}) and "/v1/run-demo" in schema.get("paths", {}),
            "Unexpected OpenAPI schema")
    print("PASS /openapi.json: HTTP 200, expected API contract")
    kind, body = get(port, "/")
    require(kind == "text/html" and "Safe Agent Playground" in body, "Unexpected playground HTML")
    print("PASS /: HTTP 200, playground HTML")
    if process is not None:
        require(process.poll() is None, "Native server exited during smoke test")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--port", type=int, default=8000, help="Existing server port (default 8000)")
    group.add_argument("--start-native", action="store_true", help="Launch and stop an isolated Uvicorn process")
    args = parser.parse_args()
    if not args.start_native:
        verify(args.port)
        return
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=Path(__file__).resolve().parents[1],
    )
    try:
        verify(port, process)
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(f"FAIL: {exc}")

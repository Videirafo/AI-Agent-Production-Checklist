"""Regression coverage for a container that resets HTTP while starting."""
from scripts import smoke_http


def test_transient_connection_reset_is_retried(monkeypatch):
    responses = {
        "/health": ("application/json", '{"status":"ok","service":"safe-agent-api","version":"0.6.0"}'),
        "/docs": ("text/html", "<div id='swagger-ui'></div>"),
        "/openapi.json": ("application/json", '{"info":{"title":"Safe Agent API"},"paths":{"/health":{},"/v1/run-demo":{}}}'),
        "/": ("text/html", "Safe Agent Playground"),
    }
    calls = []

    def fake_get(port, path):
        calls.append(path)
        if len(calls) == 1:
            raise ConnectionResetError("service still starting")
        return responses[path]

    monkeypatch.setattr(smoke_http, "get", fake_get)
    monkeypatch.setattr(smoke_http.time, "sleep", lambda _: None)
    smoke_http.verify(8000)
    assert calls == ["/health", "/health", "/docs", "/openapi.json", "/"]

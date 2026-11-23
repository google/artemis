"""Check the managed worker's actual HTTP request for both provider schemas."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from uuid import uuid4

import pytest

from artemis.config import initialize_llm_config
from artemis.config.run_model import MODEL_ENV, MODEL_KEY_ENV, RunModel, current_run_model
from artemis.services.llm import _resolve_endpoint
from artemis.llm.router import ModelFactory


@pytest.mark.parametrize(
    ("schema", "key"), [("openai", "scoped-key"), ("anthropic", ""), ("anthropic", "scoped-key")]
)
def test_platform_model_is_used_for_wire_request(monkeypatch, schema, key):
    received = []

    class Provider(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            received.append((self.path, dict(self.headers), payload))
            if schema == "openai":
                body = {
                    "id": "fixture",
                    "object": "chat.completion",
                    "created": 1,
                    "model": payload["model"],
                    "choices": [
                        {
                            "index": 0,
                            "finish_reason": "stop",
                            "message": {"role": "assistant", "content": "OK"},
                        }
                    ],
                }
            else:
                body = {
                    "id": "fixture",
                    "type": "message",
                    "role": "assistant",
                    "model": payload["model"],
                    "stop_reason": "end_turn",
                    "content": [{"type": "text", "text": "OK"}],
                    "usage": {"input_tokens": 1, "output_tokens": 1},
                }
            data = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Provider)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        spec = RunModel(
            config_id=uuid4(),
            revision=2,
            model_id="fixture/platform-model",
            api_schema=schema,
            url=f"http://127.0.0.1:{server.server_port}/v1",
            context_window=32768,
            thinking_effort="high",
        )
        current_run_model.cache_clear()
        monkeypatch.setenv(MODEL_ENV, spec.model_dump_json())
        monkeypatch.setenv(MODEL_KEY_ENV, key)
        monkeypatch.setenv("OPENAI_API_KEY", "unrelated-node-key")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "unrelated-node-key")
        monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "unrelated-auth-token")
        config = initialize_llm_config()
        assert config.planner.model == spec.model_id
        from third_party.mobile_use.config.llm import settings

        monkeypatch.setattr(settings, "OPENAI_API_KEY", None)
        monkeypatch.setattr(settings, "ANTHROPIC_API_KEY", None)
        # The SDK builder repeats this validation after initialize_llm_config.
        # A per-task credential must never require a node-local credential.
        config.validate_providers()
        assert MODEL_KEY_ENV not in os.environ
        endpoint = _resolve_endpoint(None, "operator", use_fallback=True)
        assert endpoint.model_name == spec.model_id and endpoint.api_base == spec.url
        assert ModelFactory.create_model(endpoint).invoke("Reply OK").content == "OK"
        path, headers, payload = received[0]
        headers = {k.lower(): v for k, v in headers.items()}
        assert payload["model"] == spec.model_id
        assert "unrelated" not in json.dumps(headers)
        if schema == "openai":
            assert path == "/v1/chat/completions"
            assert headers["authorization"] == f"Bearer {key}"
            assert payload["reasoning_effort"] == "high"
        else:
            assert path == "/v1/messages"
            assert headers.get("x-api-key") == (key or None)
            assert "authorization" not in headers
            assert payload["thinking"] == {"type": "adaptive"}
            assert payload["output_config"]["effort"] == "high"
        # Standalone runs must retain their original credential validation.
        current_run_model.cache_clear()
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with pytest.raises(Exception, match="requires"):
            config.validate_providers()
    finally:
        current_run_model.cache_clear()
        server.shutdown()
        server.server_close()
        thread.join()

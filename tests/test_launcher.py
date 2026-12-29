"""The command line and environment with which Antigravity CLI is started."""

import json
import os
import types
from contextlib import contextmanager

import pytest

from antigravapter import launcher
from antigravapter.config import Config, Provider
from antigravapter.credentials import store_token
from antigravapter.errors import AntigravError
from antigravapter.launcher import build_invocation, create_gateway, launch, preflight, token_limits

LOCAL = {"gateway_url": "http://127.0.0.1:8765", "gateway_token": "local"}


@pytest.fixture(autouse=True)
def antigravity(monkeypatch, tmp_path):
    """Antigravity CLI is on PATH, and nothing of the user's own settings is read."""
    for name in ("DEMO_TOKEN", *launcher._INHERITED_SETTINGS):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AGY_CA_CACHE", str(tmp_path / "cache" / "models.json"))
    monkeypatch.setattr(launcher, "find_program", lambda _: "agy.exe")
    monkeypatch.setattr(launcher, "detect_version", lambda _: (1, 6, 5))


def session(tmp_path, **settings):
    provider = Provider("demo", "Demo", "https://provider.test/v1", **settings)
    config = Config({"demo": provider}, path=tmp_path / "config.toml")
    store_token(config, "demo", "provider-key")
    return config, provider


def test_antigravity_gets_the_model_and_the_gateway(tmp_path):
    config, provider = session(tmp_path, model_limits={"context_window": 100_000, "max_output_tokens": 20_000})
    args, env = build_invocation(config, provider, "vendor/model:free", "default", [], **LOCAL)
    assert args[:2] == ["agy.exe", "--settings"]
    assert args[3:] == ["--no-server", "--model", "demo/vendor/model:free"]
    assert json.loads(args[2]) == {
        "modelProvider": "gemini",
        "customModelsConfig": {
            "customModels": {
                "demo/vendor/model:free": {
                    "modelName": "gemini-api://127.0.0.1:8765/models/vendor-model-free",
                    "label": "vendor/model:free",
                    "maxTokens": 80_000,
                    "maxOutputTokens": 20_000,
                }
            }
        },
    }
    assert env["GOOGLE_GEMINI_BASE_URL"] == "http://127.0.0.1:8765"


def test_only_the_local_token_reaches_antigravity(tmp_path, monkeypatch):
    config, provider = session(tmp_path)
    monkeypatch.setenv("DEMO_TOKEN", "provider-key")
    args, env = build_invocation(config, provider, "m", "default", [], **LOCAL)
    assert env["GEMINI_API_KEY"] == "local" and "local" not in args
    assert "provider-key" not in " ".join([*args, *env.values()])


def test_settings_for_another_provider_are_not_inherited(tmp_path, monkeypatch):
    config, provider = session(tmp_path)
    for name in launcher._INHERITED_SETTINGS:
        monkeypatch.setenv(name, "other")
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "kept")
    before = dict(os.environ)
    _, env = build_invocation(config, provider, "m", "default", [], **LOCAL)
    assert "other" not in env.values() and env["GOOGLE_CLOUD_PROJECT"] == "kept"
    assert dict(os.environ) == before


def test_the_gateway_is_reached_past_a_proxy(tmp_path, monkeypatch):
    config, provider = session(tmp_path)
    monkeypatch.setenv("NO_PROXY", "internal.test")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.test:8080")
    _, env = build_invocation(config, provider, "m", "default", [], **LOCAL)
    assert {"internal.test", "127.0.0.1", "localhost"} <= set(env["NO_PROXY"].split(","))
    assert env["HTTPS_PROXY"] == "http://proxy.test:8080"


@pytest.mark.parametrize(
    ("mode", "extra", "expected"),
    [
        ("print", ["hello"], ["-p", "hello"]),
        ("continue", [], ["--continue"]),
        ("resume", ["id", "--mode", "plan"], ["--conversation", "id", "--mode", "plan"]),
        ("run", ["-i", "hello"], ["-i", "hello"]),
        ("run", ["--", "--server"], ["--", "--server"]),
    ],
)
def test_modes_and_further_arguments(tmp_path, mode, extra, expected):
    config, provider = session(tmp_path)
    args, _ = build_invocation(config, provider, "m", "high", extra, mode, **LOCAL)
    assert args[3:] == ["--no-server", "--model", "demo/m", "--effort", "high", *expected]


@pytest.mark.parametrize("option", ["--settings", "-settings", "--settings={}", "--server", "--remote-agent"])
def test_options_that_leave_the_provider_are_refused(tmp_path, option):
    config, provider = session(tmp_path)
    with pytest.raises(AntigravError, match="without your provider"):
        build_invocation(config, provider, "m", "default", ["-i", option], **LOCAL)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"model": " "}, "Choose a model"),
        ({"effort": "extreme"}, "effort"),
        ({"mode": "other"}, "mode"),
        ({"extra": ["a\0b"]}, "NUL"),
        ({"mode": "resume"}, "CONVERSATION_ID"),
        ({"mode": "resume", "extra": ["--mode", "plan"]}, "CONVERSATION_ID"),
    ],
)
def test_unusable_choices_are_refused(tmp_path, change, message):
    config, provider = session(tmp_path)
    choice = {"model": "m", "effort": "default", "extra": [], **change}
    with pytest.raises(AntigravError, match=message):
        build_invocation(config, provider, **choice, **LOCAL)


def test_a_release_without_the_needed_options_is_refused(tmp_path, monkeypatch):
    config, provider = session(tmp_path)
    monkeypatch.setattr(launcher, "detect_version", lambda _: (1, 5, 9))
    with pytest.raises(AntigravError, match=r"1\.5\.9 is too old.*agy update"):
        build_invocation(config, provider, "m", "default", [], **LOCAL)
    monkeypatch.setattr(launcher, "detect_version", lambda _: None)
    assert build_invocation(config, provider, "m", "default", [], **LOCAL)


def test_a_missing_cli_is_explained(tmp_path, monkeypatch):
    config, provider = session(tmp_path)
    monkeypatch.setattr(launcher, "find_program", lambda _: None)
    with pytest.raises(AntigravError, match="antigravity.google/docs/install"):
        build_invocation(config, provider, "m", "default", [], **LOCAL)


@pytest.mark.parametrize("protocol", ["chat", "responses", "messages"])
@pytest.mark.parametrize("address", ["https://provider.test/api", "https://provider.test/api/v1/"])
def test_the_gateway_adapts_requests_and_explains_failures(tmp_path, protocol, address):
    config, provider = session(tmp_path, protocol=protocol, auth_mode="api_key")
    provider.base_url = address
    gateway, _ = create_gateway(config, provider, "m")
    expected = address.rstrip("/")
    if protocol == "messages" and not expected.endswith("/v1"):
        expected += "/v1"
    assert gateway.upstream_base_url == expected and gateway.upstream_protocol == protocol
    assert gateway.gemini_model == "m" and gateway.adapt_requests and gateway.cli_notices
    assert gateway.client_profile == ("strict" if protocol == "messages" else "claude")
    assert gateway.retry_policy.enabled and gateway.auth_style == "x-api-key"
    assert gateway.inbound_token != "provider-key"


def test_retries_can_be_turned_off(tmp_path):
    config, provider = session(tmp_path)
    config.retry = {"enabled": False}
    assert create_gateway(config, provider, "m")[0].retry_policy is None


def test_preflight_reports_a_missing_key(tmp_path):
    config, provider = session(tmp_path)
    preflight(config, provider, "m", "default")
    (tmp_path / ".env").unlink()
    with pytest.raises(AntigravError, match="No API key"):
        preflight(config, provider, "m", "default")


def test_the_gateway_closes_with_antigravity(tmp_path, monkeypatch):
    config, provider = session(tmp_path)
    events = []

    @contextmanager
    def gateway_session(gateway, **_):
        events.append("open")
        try:
            yield "http://127.0.0.1:8765"
        finally:
            events.append("closed")

    def run(args, env, check):
        events.append(env["GOOGLE_GEMINI_BASE_URL"])
        return types.SimpleNamespace(returncode=3)

    gateway = create_gateway(config, provider, "m")[0]
    monkeypatch.setattr(launcher, "create_gateway", lambda *_: (gateway, gateway_session))
    monkeypatch.setattr(launcher.subprocess, "run", run)
    assert launch(config, provider, "m", "default", []) == 3
    assert events == ["open", "http://127.0.0.1:8765", "closed"]


def test_a_cli_that_cannot_start_is_reported(tmp_path, monkeypatch):
    config, provider = session(tmp_path)

    def run(*_, **__):
        raise PermissionError("blocked by policy")

    monkeypatch.setattr(launcher.subprocess, "run", run)
    with pytest.raises(AntigravError, match="blocked by policy"):
        launch(config, provider, "m", "default", [])


def test_an_answer_limit_above_the_context_leaves_room_for_the_conversation(tmp_path):
    _, provider = session(tmp_path)
    provider.model_limits = {"max_output_tokens": 200_000}
    limits = token_limits(provider, {"context_window_tokens": 100_000})
    assert limits == {"maxTokens": 50_000, "maxOutputTokens": 50_000}

"""Start Antigravity CLI with a provider through the local gateway.

Antigravity CLI speaks only the Gemini API. The gateway answers it and calls the
provider through the API that the provider has.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import subprocess
from typing import Any

from .catalog import cached_model_limits
from .command import command_prefix, find_program, foreground_child
from .config import EFFORTS, Config, Provider, api_prefix, cache_path, config_path, retry_policy, secret_var
from .credentials import get_token
from .errors import AntigravError
from .gateway_options import runtime_options, session_options, validate_gateway_limits
from .harness import MINIMUM_VERSION, describe, detect_version, too_old
from .key_file import checked_key
from .provider_url import bypass_loopback_proxy
from .retry_log import RetryLog, show_report

#: Pictures and PDFs travel inside every request; Anthropic accepts 32 MB as well.
MAX_REQUEST_BYTES = 32 * 1024 * 1024
#: What a model is given when neither the user nor the provider names its limits.
_CONTEXT_TOKENS = 128_000
_ANSWER_TOKENS = 32_000
#: Settings of another provider; a Google key would win over the token of the gateway.
_INHERITED_SETTINGS = (
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GOOGLE_GEMINI_BASE_URL",
    "GOOGLE_GENAI_USE_VERTEXAI",
    "GOOGLE_VERTEX_BASE_URL",
)
#: Options with which Antigravity CLI would leave the gateway.
_FOREIGN_OPTIONS = {"settings", "server", "remote-agent"}
_MODES = {"run": [], "print": ["-p"], "continue": ["--continue"], "resume": ["--conversation"]}


def token_limits(provider: Provider, reported: dict) -> dict[str, int]:
    """Antigravity CLI's limits, from ``model_limits`` or else from the provider's model list.

    Antigravity CLI shortens a long conversation only by these numbers, not when the provider refuses it.
    """
    manual = provider.model_limits
    output = manual.get("max_output_tokens")
    context = manual.get("context_window") or reported.get("context_window_tokens")
    if context is None:
        context = max(_CONTEXT_TOKENS, 2 * (output or 0))
    if output is None:
        output = max(1, min(reported.get("max_output_tokens") or _ANSWER_TOKENS, context // 4))
    elif output >= context:  # Half leaves room for a conversation; none would be left otherwise.
        output = max(1, context // 2)
    return {"maxTokens": max(1, context - output), "maxOutputTokens": output}


def session_limits(config: Config, provider: Provider, model: str) -> dict[str, int]:
    try:
        reported = cached_model_limits(config, provider, model)
    except (OSError, RuntimeError, ValueError):
        reported = {}  # Never fail a launch over the optional catalog cache.
    return token_limits(provider, reported)


def _session_settings(config: Config, provider: Provider, model: str, gateway_url: str) -> tuple[str, str]:
    """The model's name in Antigravity CLI, and the settings that add it for this session."""
    # With the provider's ID, the name cannot be that of one of Google's models.
    name = f"{provider.id}/{model}"
    # Antigravity CLI refuses an address with escaped characters. The gateway sends the exact model ID.
    address = f"{gateway_url.removeprefix('http://')}/models/{re.sub('[^A-Za-z0-9._-]+', '-', model)}"
    entry: dict[str, Any] = {"modelName": "gemini-api://" + address, "label": model}
    entry.update(session_limits(config, provider, model))
    settings = {"modelProvider": "gemini", "customModelsConfig": {"customModels": {name: entry}}}
    return name, json.dumps(settings)


def _child_environment(provider: Provider, gateway_url: str, gateway_token: str) -> dict[str, str]:
    """Antigravity CLI's environment: where it connects and with which key."""
    env = {name: value for name, value in os.environ.items() if name.upper() not in _INHERITED_SETTINGS}
    env.pop(secret_var(provider.id), None)
    # Titles, web search and subagents use Google's models by name, at this address.
    env.update(GEMINI_API_KEY=gateway_token, GOOGLE_GEMINI_BASE_URL=gateway_url)
    bypass_loopback_proxy(env)
    return env


def find_antigravity() -> list[str]:
    executable = find_program("agy")
    if not executable:
        raise AntigravError(
            "Antigravity CLI was not found on PATH. Install it as shown at https://antigravity.google/docs/install, "
            "then open a new terminal."
        )
    try:
        return command_prefix(executable, "agy", "@google/antigravity-cli")
    except ValueError as exc:
        raise AntigravError(str(exc)) from None


def _check_arguments(args: list[str]) -> None:
    for arg in args:
        if arg == "--":
            return
        option = arg.lstrip("-").partition("=")[0]
        if arg.startswith("-") and option in _FOREIGN_OPTIONS:
            raise AntigravError(f"--{option} would start the session without your provider. Leave it out.")


def build_invocation(
    config: Config,
    provider: Provider,
    model: str,
    effort: str,
    extra: list[str],
    mode: str = "run",
    *,
    gateway_url: str,
    gateway_token: str,
) -> tuple[list[str], dict[str, str]]:
    """The command line and environment that start Antigravity CLI with this provider."""
    if not model.strip():
        raise AntigravError("Choose a model or enter its exact model ID.")
    if effort not in EFFORTS:
        raise AntigravError("Invalid effort level.")
    if mode not in _MODES:
        raise AntigravError("Unsupported launch mode.")
    if any(not isinstance(arg, str) or "\0" in arg for arg in (model, *extra)):
        raise AntigravError("CLI arguments must be strings without NUL characters.")
    _check_arguments(extra)
    prefix = find_antigravity()
    version = detect_version(prefix)
    if version is not None and too_old(version):
        raise AntigravError(
            f"Antigravity CLI {describe(version)} is too old to use your own provider. "
            f"Update it to {describe(MINIMUM_VERSION)} or newer: agy update"
        )
    name, settings = _session_settings(config, provider, model, gateway_url)
    # A shared server would keep the address of an earlier session.
    args = [*prefix, "--settings", settings, "--no-server", "--model", name]
    if effort != "default":
        args += ["--effort", effort]
    if mode == "resume" and not (extra and not extra[0].startswith("-")):
        raise AntigravError("Add the conversation to resume: agy-ca resume -- CONVERSATION_ID")
    args += [*_MODES[mode], *extra]
    return args, _child_environment(provider, gateway_url, gateway_token)


def provider_key(config: Config, provider: Provider) -> str:
    token = get_token(config, provider.id)
    if not token:
        raise AntigravError(f"No API key is saved for {provider.display_name}. Run agy-ca setup and paste it.")
    return checked_key(token)


def create_gateway(config: Config, provider: Provider, model: str):
    """The configuration of this session's gateway, and the function that runs it."""
    try:
        from protoverta.automatic_reasoning import automatic_route_reasoning
        from protoverta.core import Protocol
        from protoverta.server import GatewayConfig, gateway_session
    except ImportError as exc:
        raise AntigravError("A part of AntigravApter is missing. Run its installer again.") from exc
    key = provider_key(config, provider)
    upstream = Protocol(provider.protocol)
    # The gateway treats a Gemini request as one of the Messages API.
    reasoning, _, reasoning_output = automatic_route_reasoning(Protocol.MESSAGES.value, upstream.value)
    options: dict[str, Any] = {
        "gemini_model": model,
        "upstream_reasoning": reasoning,
        "reasoning_output": reasoning_output,
        "max_body_bytes": MAX_REQUEST_BYTES,
        "adapt_requests": True,
        "cli_notices": True,
        "retry_log": RetryLog(cache_path(config).parent / "retry.log"),
    }
    if upstream != Protocol.MESSAGES:
        options.update(client_profile="claude", messages_usage_policy="deferred")
    try:
        options.update(runtime_options(provider.gateway_runtime, "gateway", config.path or config_path()))
        options.update(validate_gateway_limits(provider.gateway_limits, "gateway"))
        policy = retry_policy(config)
        if policy.enabled and policy.max_retries:
            options["retry_policy"] = policy
        gateway = GatewayConfig(
            upstream,
            api_prefix(provider),
            key,
            secrets.token_urlsafe(32),
            "x-api-key" if provider.auth_mode == "api_key" else "bearer",
            **options,
        )
    except (ImportError, OSError, TypeError, ValueError) as exc:
        raise AntigravError(f"Cannot start the local gateway for {provider.display_name}: {exc}") from exc
    return gateway, gateway_session


def preflight(config: Config, provider: Provider, model: str, effort: str) -> None:
    """Report whatever would stop the launch while the setup page is still open."""
    create_gateway(config, provider, model)
    build_invocation(config, provider, model, effort, [], gateway_url="http://127.0.0.1:0", gateway_token="preflight")


def launch(config: Config, provider: Provider, model: str, effort: str, extra: list[str], mode: str = "run") -> int:
    gateway, gateway_session = create_gateway(config, provider, model)
    try:
        with (
            session_options(config.path or config_path(), provider) as observer,
            gateway_session(gateway, **observer) as origin,
        ):
            args, env = build_invocation(
                config, provider, model, effort, extra, mode, gateway_url=origin, gateway_token=gateway.inbound_token
            )
            with foreground_child():
                code = subprocess.run(args, env=env, check=False).returncode
    except OSError as exc:
        raise AntigravError(f"Could not start Antigravity CLI: {exc}") from exc
    show_report(gateway.retry_log)
    return code

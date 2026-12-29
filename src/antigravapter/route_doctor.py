"""Short live requests that show what a provider's model can do."""

from __future__ import annotations

from typing import Any

from .config import Config, Provider
from .errors import AntigravError
from .launcher import create_gateway


def check_provider(config: Config, provider: Provider, model: str) -> list[dict[str, Any]]:
    """Text, streaming, tools and history through the session's gateway."""
    gateway, _ = create_gateway(config, provider, model)
    try:
        from protoverta.certification import CASES, check_route

        return check_route(gateway, model, "messages", cases=tuple(CASES), allow_live=True)
    except (ImportError, OSError, ValueError, TypeError) as exc:
        raise AntigravError(f"The provider could not be checked: {exc}") from None

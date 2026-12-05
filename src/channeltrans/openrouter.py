"""Requests to OpenRouter, which hosts the optional models (reranking, librarian, headings).

Everything else in channeltrans runs locally; whatever goes through this module leaves
the machine.
"""

from __future__ import annotations

import http.client
import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Sequence
from typing import Any

API_KEY_ENV = "OPENROUTER_API_KEY"

_BASE_URL = "https://openrouter.ai/api/"


class OpenRouterError(Exception):
    """No API key is configured, or OpenRouter could not be reached or refused the request."""


def api_key() -> str:
    key = os.environ.get(API_KEY_ENV)
    if not key:
        raise OpenRouterError(f"This needs an OpenRouter API key in {API_KEY_ENV}.")
    return key


def post(
    path: str,
    body: dict[str, Any],
    key: str,
    *,
    timeout_s: float,
    retry_pauses_s: Sequence[float] = (0.0,),
) -> Any:
    """POST a JSON body and return the parsed JSON answer.

    Rate limiting, server errors and connection failures are retried once per entry of
    ``retry_pauses_s``, after that many seconds; other HTTP errors fail at once.
    """
    data = json.dumps(body).encode()
    for pause_s in (*retry_pauses_s, None):
        request = urllib.request.Request(
            _BASE_URL + path,
            data=data,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout_s) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if pause_s is None or not (exc.code == 429 or exc.code >= 500):
                raise OpenRouterError(
                    f"OpenRouter answered HTTP {exc.code}: {exc.read(300).decode(errors='replace')}"
                ) from exc
        except (OSError, http.client.HTTPException) as exc:
            if pause_s is None:
                raise OpenRouterError(f"OpenRouter could not be reached: {exc}") from exc
        except ValueError as exc:
            raise OpenRouterError(f"OpenRouter's answer is not JSON: {exc}") from exc
        time.sleep(pause_s)
    raise AssertionError("unreachable")

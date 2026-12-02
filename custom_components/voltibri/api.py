# Copyright 2026 The voltibri Authors
# SPDX-License-Identifier: Apache-2.0

"""HTTP client of voltibri (GET /api/homeassistant)."""

from __future__ import annotations

from typing import Any

import aiohttp


class CannotConnect(Exception):
    """voltibri is not reachable or answers unexpectedly."""


class InvalidAuth(Exception):
    """The access token is invalid or lacks permission."""


async def fetch(session: aiohttp.ClientSession, url: str, token: str) -> dict[str, Any]:
    """Return the answer of voltibri."""
    try:
        async with session.get(
            f"{url.rstrip('/')}/api/homeassistant",
            headers={"Authorization": f"Bearer {token}"},
            timeout=aiohttp.ClientTimeout(total=10),
            allow_redirects=False,  # never hand the token to another address
        ) as resp:
            if resp.status in (401, 403):
                raise InvalidAuth
            if resp.status != 200:
                raise CannotConnect(f"HTTP {resp.status}")
            data = await resp.json()
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise CannotConnect(str(err)) from err
    if not isinstance(data, dict) or not isinstance(data.get("values"), list):
        raise CannotConnect("unexpected answer")
    return data

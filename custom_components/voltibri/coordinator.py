# Copyright 2026 The voltibri Authors
# SPDX-License-Identifier: Apache-2.0

"""Polls voltibri."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_TOKEN, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import CannotConnect, InvalidAuth, fetch
from .const import CONF_INTERVAL, DEFAULT_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class VoltibriCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Fetches all values; data maps the key of a value to the value."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                seconds=entry.data.get(CONF_INTERVAL, DEFAULT_INTERVAL)
            ),
        )
        self.entry = entry
        self.version: str | None = None

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        try:
            answer = await fetch(
                async_get_clientsession(self.hass),
                self.entry.data[CONF_URL],
                self.entry.data[CONF_TOKEN],
            )
        except InvalidAuth as err:
            raise ConfigEntryAuthFailed("access token rejected") from err
        except CannotConnect as err:
            raise UpdateFailed(str(err)) from err
        if not answer.get("available"):
            raise UpdateFailed("voltibri has no current measurement")
        self.version = answer.get("version")
        return {v["key"]: v for v in answer["values"]}

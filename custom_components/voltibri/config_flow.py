# Copyright 2026 The voltibri Authors
# SPDX-License-Identifier: Apache-2.0

"""Setup dialog: address and access token of voltibri."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from yarl import URL

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_TOKEN, CONF_URL
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import CannotConnect, InvalidAuth, fetch
from .const import CONF_INTERVAL, DEFAULT_INTERVAL, DOMAIN

PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
INTERVAL = vol.All(vol.Coerce(int), vol.Range(min=5, max=3600))


def clean_url(text: str) -> str | None:
    """Return the address without trailing slash, None if it is none."""
    text = text.strip().rstrip("/")
    if "://" not in text:
        text = f"http://{text}"
    try:
        url = URL(text)
    except ValueError:
        return None
    if url.scheme not in ("http", "https") or not url.host:
        return None
    return text


# an example address: Home Assistant wants no URLs in the translations
EXAMPLE = {"example_url": "http://voltibri.local:7070"}

class VoltibriConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handles setup, reconfiguration and a new token."""

    VERSION = 1

    async def _check(self, url: str, token: str) -> dict[str, str]:
        try:
            await fetch(async_get_clientsession(self.hass), url, token)
        except InvalidAuth:
            return {"base": "invalid_auth"}
        except CannotConnect:
            return {"base": "cannot_connect"}
        return {}

    def _schema(self, data: Mapping[str, Any]) -> vol.Schema:
        return vol.Schema(
            {
                vol.Required(CONF_URL, default=data.get(CONF_URL, vol.UNDEFINED)): str,
                vol.Required(
                    CONF_TOKEN, default=data.get(CONF_TOKEN, vol.UNDEFINED)
                ): PASSWORD,
                vol.Required(
                    CONF_INTERVAL, default=data.get(CONF_INTERVAL, DEFAULT_INTERVAL)
                ): INTERVAL,
            }
        )

    async def _validate(
        self, user_input: dict[str, Any]
    ) -> tuple[dict[str, Any], dict[str, str]]:
        url = clean_url(user_input[CONF_URL])
        if url is None:
            return user_input, {CONF_URL: "invalid_url"}
        data = {**user_input, CONF_URL: url, CONF_TOKEN: user_input[CONF_TOKEN].strip()}
        return data, await self._check(url, data[CONF_TOKEN])

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """First setup."""
        errors: dict[str, str] = {}
        data: dict[str, Any] = user_input or {}
        if user_input is not None:
            data, errors = await self._validate(user_input)
            if not errors:
                self._async_abort_entries_match({CONF_URL: data[CONF_URL]})
                return self.async_create_entry(title="voltibri", data=data)
        return self.async_show_form(
            step_id="user",
            data_schema=self._schema(data),
            errors=errors,
            description_placeholders=EXAMPLE,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change address, token or interval."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        data: Mapping[str, Any] = user_input or entry.data
        if user_input is not None:
            data, errors = await self._validate(user_input)
            if not errors:
                return self.async_update_reload_and_abort(entry, data=data)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self._schema(data),
            errors=errors,
            description_placeholders=EXAMPLE,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """The token was revoked."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new token."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            errors = await self._check(entry.data[CONF_URL], token)
            if not errors:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_TOKEN: token}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_TOKEN): PASSWORD}),
            errors=errors,
        )

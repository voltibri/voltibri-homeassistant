# Copyright 2026 The voltibri Authors
# SPDX-License-Identifier: Apache-2.0

"""Common base of the entities."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import VoltibriCoordinator


class VoltibriEntity(CoordinatorEntity[VoltibriCoordinator]):
    """One value of voltibri."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: VoltibriCoordinator, key: str) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._key = key
        desc = coordinator.data[key]
        entry = coordinator.entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = desc["name"]
        self._attr_icon = desc.get("icon")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            entry_type=DeviceEntryType.SERVICE,
            name="voltibri",
            manufacturer="voltibri",
            model="Energiemanagement",
            sw_version=coordinator.version,
            configuration_url=entry.data["url"],
        )

    @property
    def available(self) -> bool:
        """Values of removed devices are unavailable."""
        return super().available and self._key in self.coordinator.data

    @property
    def current(self) -> Any:
        """The current value, None if it is unknown."""
        return self.coordinator.data.get(self._key, {}).get("value")


def setup_platform(
    entry: ConfigEntry,
    add: AddEntitiesCallback,
    platform: str,
    create: Callable[[VoltibriCoordinator, str], VoltibriEntity],
) -> None:
    """Add an entity per value, also for devices set up in voltibri later."""
    coordinator: VoltibriCoordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def add_new() -> None:
        new = [
            key
            for key, desc in (coordinator.data or {}).items()
            if desc["platform"] == platform and key not in known
        ]
        known.update(new)
        if new:
            add([create(coordinator, key) for key in new])

    add_new()
    entry.async_on_unload(coordinator.async_add_listener(add_new))

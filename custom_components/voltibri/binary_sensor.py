# Copyright 2026 The voltibri Authors
# SPDX-License-Identifier: Apache-2.0

"""Binary sensors: wallboxes."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import VoltibriCoordinator
from .entity import VoltibriEntity, setup_platform


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up the binary sensors."""
    setup_platform(entry, async_add_entities, "binary_sensor", VoltibriBinarySensor)


class VoltibriBinarySensor(VoltibriEntity, BinarySensorEntity):
    """A state that is on or off."""

    def __init__(self, coordinator: VoltibriCoordinator, key: str) -> None:
        """Initialize."""
        super().__init__(coordinator, key)
        self._attr_device_class = coordinator.data[key].get("deviceClass")

    @property
    def is_on(self) -> bool | None:
        """Whether the state is on."""
        return self.current

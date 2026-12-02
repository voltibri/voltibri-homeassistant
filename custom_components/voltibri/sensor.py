# Copyright 2026 The voltibri Authors
# SPDX-License-Identifier: Apache-2.0

"""Sensors: power, energy, state of charge, prices."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import VoltibriCoordinator
from .entity import VoltibriEntity, setup_platform


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up the sensors."""
    setup_platform(entry, async_add_entities, "sensor", VoltibriSensor)


class VoltibriSensor(VoltibriEntity, SensorEntity):
    """A measured or counted value."""

    def __init__(self, coordinator: VoltibriCoordinator, key: str) -> None:
        """Initialize."""
        super().__init__(coordinator, key)
        desc = coordinator.data[key]
        self._attr_native_unit_of_measurement = desc.get("unit")
        self._attr_device_class = desc.get("deviceClass")
        self._attr_state_class = desc.get("stateClass")
        self._attr_suggested_display_precision = desc.get("precision")

    @property
    def native_value(self) -> float | str | None:
        """The current value."""
        return self.current

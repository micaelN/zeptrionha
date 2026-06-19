"""Binary sensors for Zeptrion Air smart buttons."""
from __future__ import annotations

import asyncio
import logging
from typing import Dict

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.core import HomeAssistant, callback

from . import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_platform(hass: HomeAssistant, config, async_add_entities: AddEntitiesCallback, discovery_info=None):
    """Set up the Zeptrion Air binary sensors.

    This platform creates binary sensors for SmartButtons (press events).
    """
    hub = hass.data.get(DOMAIN, {}).get("hub")
    if hub is None:
        _LOGGER.error("Zeptrion hub not available")
        return

    entities: Dict[str, ZeptrionSmartButtonSensor] = {}

    def _register_panel(panel):
        for btn in panel.all_buttons:
            if btn and getattr(btn, "is_smart", False):
                unique_id = f"{panel.name}_{btn.id}"
                if unique_id in entities:
                    continue
                ent = ZeptrionSmartButtonSensor(panel, btn)
                entities[unique_id] = ent
                hass.add_job(async_add_entities, [ent])

    # register already present panels
    for panel in hub.all_panels:
        _register_panel(panel)

    # listen for new panels
    try:
        hub.register_for_new_found_panels(_register_panel)
    except Exception:  # pragma: no cover - defensive
        _LOGGER.exception("Failed to register new panel callback")


class ZeptrionSmartButtonSensor(BinarySensorEntity):
    """Represents a SmartButton press as a momentary binary sensor."""

    def __init__(self, panel, button):
        self._panel = panel
        self._button = button
        self._attr_is_on = False
        self._attr_name = f"{panel.name} {button['friendly_name'] if isinstance(button._info, dict) else button.name}"
        self._unique_id = f"{panel.name}_{button.id}"

    @property
    def unique_id(self):
        return self._unique_id

    @property
    def is_on(self):
        return self._attr_is_on

    async def async_added_to_hass(self):
        def _pressed(info):
            self._attr_is_on = True
            self.async_write_ha_state()
            # reset after short delay
            asyncio.run_coroutine_threadsafe(self._reset_after(), asyncio.get_event_loop())

        self._button.listen_to(_pressed)

    async def _reset_after(self):
        await asyncio.sleep(1.0)
        self._attr_is_on = False
        self.async_write_ha_state()

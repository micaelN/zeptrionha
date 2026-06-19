"""Switch platform for Zeptrion Air light channels."""
from __future__ import annotations

import logging

from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.core import HomeAssistant

from . import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_platform(hass: HomeAssistant, config, async_add_entities: AddEntitiesCallback, discovery_info=None):
    """Set up the Zeptrion Air switches for LightButton channels."""
    hub = hass.data.get(DOMAIN, {}).get("hub")
    if hub is None:
        _LOGGER.error("Zeptrion hub not available")
        return

    entities = []

    def _register_panel(panel):
        for btn in panel.all_buttons:
            if btn and not getattr(btn, "is_smart", False) and str(btn.cat) in ['1', '3']:
                entities.append(ZeptrionLightSwitch(panel, btn))

    for panel in hub.all_panels:
        _register_panel(panel)

    try:
        hub.register_for_new_found_panels(_register_panel)
    except Exception:  # pragma: no cover - defensive
        _LOGGER.exception("Failed to register new panel callback")

    async_add_entities(entities)


class ZeptrionLightSwitch(SwitchEntity):
    """Switch entity wrapping a LightButton."""

    def __init__(self, panel, button):
        self._panel = panel
        self._button = button
        self._attr_name = f"{panel.name} {button.name}"
        self._unique_id = f"{panel.name}_{button.id}"
        self._is_on = False

    @property
    def unique_id(self):
        return self._unique_id

    @property
    def is_on(self):
        return self._is_on

    async def async_turn_on(self, **kwargs):
        await self.hass.async_add_executor_job(self._button.turn_on_light)
        self._is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        await self.hass.async_add_executor_job(self._button.turn_off_light)
        self._is_on = False
        self.async_write_ha_state()

    async def async_update(self):
        # query device for current state using blocking call
        try:
            is_on = await self.hass.async_add_executor_job(self._button._update)
            self._is_on = bool(is_on)
        except Exception:  # pragma: no cover - defensive
            _LOGGER.exception("Failed to update light state")

"""Cover platform for Zeptrion Air blinds."""
from __future__ import annotations

import logging
from typing import List

from homeassistant.components.cover import (
    CoverEntity,
    SUPPORT_OPEN, SUPPORT_CLOSE, SUPPORT_STOP, SUPPORT_SET_POSITION,
)
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.core import HomeAssistant

from . import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_platform(hass: HomeAssistant, config, async_add_entities: AddEntitiesCallback, discovery_info=None):
    """Set up the Zeptrion Air cover entities for blinds."""
    hub = hass.data.get(DOMAIN, {}).get("hub")
    if hub is None:
        _LOGGER.error("Zeptrion hub not available")
        return

    entities: List[ZeptrionBlindCover] = []

    def _register_panel(panel):
        for btn in panel.all_buttons:
            if btn and not getattr(btn, "is_smart", False) and str(btn.cat) in ['5', '6']:
                entities.append(ZeptrionBlindCover(panel, btn))

    for panel in hub.all_panels:
        _register_panel(panel)

    try:
        hub.register_for_new_found_panels(_register_panel)
    except Exception:  # pragma: no cover - defensive
        _LOGGER.exception("Failed to register new panel callback for cover")

    async_add_entities(entities)


class ZeptrionBlindCover(CoverEntity):
    """Cover entity wrapping a BlindButton."""

    def __init__(self, panel, button):
        self._panel = panel
        self._button = button
        self._name = f"{panel.name} {button.name}"
        self._unique_id = f"{panel.name}_{button.id}"
        # device position: None = unknown, 0=open, 100=close (device convention)
        self._device_position = getattr(button, "_blind_position", None)

    @property
    def name(self):
        return self._name

    @property
    def unique_id(self):
        return self._unique_id

    @property
    def supported_features(self):
        return SUPPORT_OPEN | SUPPORT_CLOSE | SUPPORT_STOP | SUPPORT_SET_POSITION

    @property
    def is_closed(self):
        if self._device_position is None:
            return None
        return bool(self._device_position == 100)

    @property
    def current_cover_position(self):
        """Return the current position in Home Assistant scale (0 closed - 100 open).

        Device uses 0=open and 100=close; convert to HA where 0=closed,100=open.
        """
        if self._device_position is None:
            return None
        return 100 - int(self._device_position)

    async def async_open_cover(self, **kwargs):
        await self.hass.async_add_executor_job(self._button.move_up_blind)
        self._device_position = None
        self.async_write_ha_state()

    async def async_close_cover(self, **kwargs):
        await self.hass.async_add_executor_job(self._button.move_down_blind)
        self._device_position = None
        self.async_write_ha_state()

    async def async_stop_cover(self, **kwargs):
        await self.hass.async_add_executor_job(self._button.stop_blind)
        self._device_position = None
        self.async_write_ha_state()

    async def async_set_cover_position(self, **kwargs):
        position = kwargs.get("position")
        if position is None:
            return
        # HA: 0 closed -> 100 open ; device: 0 open -> 100 close
        device_pos = 100 - int(position)
        await self.hass.async_add_executor_job(self._button.go_to_position, device_pos)
        # store last requested position converted back to device scale
        self._device_position = device_pos
        self.async_write_ha_state()

    async def async_update(self):
        # No reliable query endpoint to get exact position; keep stored value if set.
        try:
            self._device_position = getattr(self._button, "_blind_position", None)
        except Exception:  # pragma: no cover - defensive
            _LOGGER.exception("Error reading blind position")

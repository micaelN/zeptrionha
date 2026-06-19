"""Home Assistant integration wrapper for the zeptrion_air_api package."""
import logging

from homeassistant.const import EVENT_HOMEASSISTANT_STOP

DOMAIN = "zeptrion_air_api"
_LOGGER = logging.getLogger(__name__)


async def async_setup(hass, config):
    """Set up the Zeptrion Air integration.

    This integration wraps the existing `zeptrion_air_api` package present
    in the repository and starts the Hub which discovers devices via
    zeroconf. New panels are emitted on the HA event bus as
    `zeptrion_air_api_new_panel` events with `name`, `ip`, `port`.
    """
    try:
        from zeptrion_air_api import Hub
    except Exception as err:  # pragma: no cover - import/runtime error
        _LOGGER.exception("Unable to import zeptrion_air_api package: %s", err)
        return False

    def _found_new_panel(panel):
        hass.bus.async_fire(
            "zeptrion_air_api_new_panel",
            {"name": getattr(panel, "name", None), "ip": getattr(panel, "ip", None), "port": getattr(panel, "port", None)},
        )

    # Instantiate Hub in executor to avoid any potential blocking
    hub = await hass.async_add_executor_job(lambda: Hub(hass.loop, _found_new_panel))
    hass.data.setdefault(DOMAIN, {})["hub"] = hub

    async def _async_shutdown(event):
        try:
            await hub.close()
        except Exception:  # pragma: no cover - defensive
            _LOGGER.exception("Error while closing zeptrion hub")

    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, lambda event: hass.async_create_task(_async_shutdown(event)))
    _LOGGER.debug("Zeptrion Air integration initialized")
    return True

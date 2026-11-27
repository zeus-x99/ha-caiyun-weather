"""Set up Caiyun Weather."""

from datetime import timedelta
import logging

from homeassistant.const import Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DOMAIN, CaiyunError, fetch_weather

PLATFORMS = [Platform.WEATHER]


async def async_setup_entry(hass, entry):
    session = async_get_clientsession(hass)

    async def update():
        try:
            return await fetch_weather(session, entry.data)
        except CaiyunError as err:
            raise UpdateFailed(str(err) or "Check your Caiyun credentials") from err

    coordinator = DataUpdateCoordinator(
        hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry,
        update_method=update, update_interval=timedelta(minutes=10),
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

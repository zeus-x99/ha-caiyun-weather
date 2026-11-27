"""Configure a Caiyun weather location."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import DOMAIN, CaiyunError, InvalidCredentials, fetch_weather

PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class CaiyunConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            location = f"{user_input['longitude']:.5f},{user_input['latitude']:.5f}"
            await self.async_set_unique_id(location)
            self._abort_if_unique_id_configured()
            try:
                await fetch_weather(async_get_clientsession(self.hass), user_input)
            except InvalidCredentials:
                errors["base"] = "invalid_auth"
            except CaiyunError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title=user_input["name"], data=user_input)

        schema = vol.Schema({
            vol.Required("name", default=self.hass.config.location_name): str,
            vol.Required("longitude", default=self.hass.config.longitude): cv.longitude,
            vol.Required("latitude", default=self.hass.config.latitude): cv.latitude,
            vol.Required("api_key"): PASSWORD,
            vol.Optional("app_secret"): PASSWORD,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

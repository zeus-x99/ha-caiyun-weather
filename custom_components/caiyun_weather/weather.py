"""Caiyun current weather and forecasts."""

from homeassistant.components.weather import WeatherEntity, WeatherEntityFeature
from homeassistant.const import UnitOfLength, UnitOfPressure, UnitOfSpeed, UnitOfTemperature
from homeassistant.core import callback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

SKY = {
    "CLEAR_DAY": "sunny", "CLEAR_NIGHT": "clear-night", "CLOUDY": "cloudy",
    "PARTLY_CLOUDY_DAY": "partlycloudy", "PARTLY_CLOUDY_NIGHT": "partlycloudy",
    "LIGHT_RAIN": "rainy", "MODERATE_RAIN": "rainy", "HEAVY_RAIN": "pouring",
    "STORM_RAIN": "pouring", "LIGHT_SNOW": "snowy", "MODERATE_SNOW": "snowy",
    "HEAVY_SNOW": "snowy", "STORM_SNOW": "snowy", "FOG": "fog",
    "LIGHT_HAZE": "fog", "MODERATE_HAZE": "fog", "HEAVY_HAZE": "fog",
    "DUST": "fog", "SAND": "fog", "WIND": "windy", "HAIL": "hail",
    "THUNDER_SHOWER": "lightning-rainy", "SLEET": "snowy-rainy",
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([CaiyunWeather(entry)])


class CaiyunWeather(CoordinatorEntity, WeatherEntity):
    _attr_attribution = "彩云天气"
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_pressure_unit = UnitOfPressure.PA
    _attr_native_visibility_unit = UnitOfLength.KILOMETERS
    _attr_native_wind_speed_unit = UnitOfSpeed.KILOMETERS_PER_HOUR
    _attr_supported_features = WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY

    def __init__(self, entry):
        super().__init__(entry.runtime_data)
        self._attr_unique_id = entry.unique_id
        self._attr_name = entry.title
        self._set_weather()

    def _set_weather(self):
        current = self.coordinator.data["realtime"]
        self._attr_condition = SKY.get(current.get("skycon"))
        self._attr_native_temperature = current["temperature"]
        self._attr_native_apparent_temperature = current.get("apparent_temperature")
        self._attr_native_pressure = current.get("pressure")
        self._attr_native_visibility = current.get("visibility")
        humidity = current.get("humidity")
        self._attr_humidity = round(humidity * 100) if humidity is not None else None
        wind = current.get("wind") or {}
        self._attr_native_wind_speed = wind.get("speed")
        self._attr_wind_bearing = wind.get("direction")

    @callback
    def _handle_coordinator_update(self):
        self._set_weather()
        super()._handle_coordinator_update()
        self.hass.async_create_task(self.async_update_listeners(None))

    def _forecast(self, period):
        data = self.coordinator.data.get(period) or {}
        daily = period == "daily"
        timestamp = "date" if daily else "datetime"
        skies = {row[timestamp]: row.get("value") for row in data.get("skycon", []) if timestamp in row}
        forecasts = []
        for row in data.get("temperature", []):
            if not (time := row.get(timestamp)):
                continue
            forecast = {
                "datetime": time,
                "native_temperature": row.get("max" if daily else "value"),
                "condition": SKY.get(skies.get(time)),
            }
            if daily:
                forecast["native_templow"] = row.get("min")
            forecasts.append(forecast)
        return forecasts

    async def async_forecast_daily(self):
        return self._forecast("daily")

    async def async_forecast_hourly(self):
        return self._forecast("hourly")

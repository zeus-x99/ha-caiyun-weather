"""Caiyun v2.6 consolidated weather API."""

import base64
import hmac
import time
from urllib.parse import quote, urlencode
from uuid import uuid4

import aiohttp
from yarl import URL

DOMAIN = "caiyun_weather"


class CaiyunError(Exception):
    """The weather service is unavailable."""


class InvalidCredentials(CaiyunError):
    """The service rejected the credentials."""


async def fetch_weather(session, settings):
    key = settings["api_key"]
    coords = f"{settings['longitude']},{settings['latitude']}"
    path = f"/v2.6/{quote(key, safe='')}/{coords}/weather"
    query = urlencode(sorted({"dailysteps": 5, "hourlysteps": 24, "unit": "metric:v2"}.items()))
    headers = {}
    if secret := settings.get("app_secret"):
        nonce = str(uuid4())
        timestamp = str(int(time.time()))
        message = f"GET:{path}:{query}:{key}:{nonce}:{timestamp}"
        digest = hmac.digest(secret.encode(), message.encode(), "sha256")
        headers = {
            "x-cy-nonce": nonce,
            "x-cy-timestamp": timestamp,
            "x-cy-signature": base64.urlsafe_b64encode(digest).decode(),
        }

    url = URL(f"https://api.caiyunapp.com{path}?{query}", encoded=True)
    try:
        async with session.get(url, headers=headers, allow_redirects=False,
                               timeout=aiohttp.ClientTimeout(total=15)) as response:
            if response.status in (400, 401, 403):
                raise InvalidCredentials
            if response.status != 200:
                raise CaiyunError(f"Caiyun returned HTTP {response.status}")
            payload = await response.json()
    except (aiohttp.ClientError, TimeoutError, ValueError):
        # Client exceptions can include the credential in the request URL.
        raise CaiyunError("Could not read the weather response") from None

    if not isinstance(payload, dict) or payload.get("status") != "ok":
        raise CaiyunError("Weather request failed")
    result = payload.get("result")
    realtime = result.get("realtime") if isinstance(result, dict) else None
    if not isinstance(realtime, dict) or realtime.get("temperature") is None:
        raise CaiyunError("Current weather is unavailable")
    return result

import os
import time
import requests
from typing import Dict, Any, Tuple
from requests.exceptions import RequestException, Timeout

API_URL = "https://api.openweathermap.org/data/2.5/weather"

# Simple in-memory cache: key -> (timestamp, data)
_cache: Dict[Tuple[str, str], Tuple[float, Dict[str, Any]]] = {}
# Track last request time per key for basic rate limiting
_last_request_ts: Dict[Tuple[str, str], float] = {}


def get_weather(
    city: str,
    units: str = "metric",
    timeout: int = 10,
    retries: int = 2,
    backoff_factor: float = 0.5,
    cache_ttl: int = 60,
    min_interval: float = 2.0,
) -> Dict[str, Any]:
    """Call OpenWeatherMap with caching and simple per-city rate limiting.

    Behavior:
    - If a cached entry exists and is fresh (age <= cache_ttl), return it with `from_cache": True`.
    - Otherwise, enforce that requests for the same (city,units) are at least `min_interval` seconds apart.
      If violated and cache exists, return cached value; if violated and no cache, return a rate_limited error.
    - On success, store response in cache with current timestamp and return with `from_cache": False`.
    """
    key = (city.lower(), units)
    now = time.time()

    # Rate limit check
    last = _last_request_ts.get(key)
    if last is not None and (now - last) < min_interval:
        # if cache exists return it, otherwise rate limit
        if key in _cache:
            ts, data = _cache[key]
            return {"city": city, "units": units, "raw": data, "from_cache": True, "rate_limited": True}
        return {"error": "rate_limited", "details": f"请求太频繁，请等待 {min_interval} 秒后重试。"}

    # Return cached if fresh
    if key in _cache:
        ts, data = _cache[key]
        if now - ts <= cache_ttl:
            return {"city": city, "units": units, "raw": data, "from_cache": True}

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return {"error": "OPENWEATHER_API_KEY 未配置。请设置环境变量或在 .env 中填写。"}

    params = {"q": city, "appid": api_key, "units": units}

    attempt = 0
    while True:
        try:
            attempt += 1
            _last_request_ts[key] = time.time()
            resp = requests.get(API_URL, params=params, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            # cache the raw data
            _cache[key] = (time.time(), data)
            return {"city": city, "units": units, "raw": data, "from_cache": False}
        except Timeout:
            err = {"error": "timeout", "details": f"请求超时（{timeout}s），尝试 {attempt}。"}
        except RequestException as e:
            err = {"error": "request_error", "details": str(e)}

        if attempt > retries:
            return {**err, "attempts": attempt}

        sleep_for = backoff_factor * (2 ** (attempt - 1))
        time.sleep(sleep_for)

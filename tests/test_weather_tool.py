import json
from requests.exceptions import Timeout
from app.tools.weather_tool import get_weather, _cache, _last_request_ts


class DummyResponse:
    def __init__(self, data, status_code=200):
        self._data = data
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code != 200:
            raise Exception(f"HTTP {self.status_code}")

    def json(self):
        return self._data


def test_get_weather_missing_api_key(monkeypatch):
    _cache.clear()
    _last_request_ts.clear()
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    result = get_weather("Beijing")
    assert "error" in result
    assert "OPENWEATHER_API_KEY" in result["error"]


def test_get_weather_retry_on_timeout(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "dummy-key")
    _cache.clear()
    _last_request_ts.clear()
    attempts = []

    def fake_get(url, params=None, timeout=None):
        attempts.append(True)
        if len(attempts) < 3:
            raise Timeout("timeout")
        return DummyResponse({"coord": {"lon": 1, "lat": 2}, "weather": [], "main": {}}, 200)

    monkeypatch.setattr("app.tools.weather_tool.requests.get", fake_get)
    result = get_weather("Beijing", retries=2, backoff_factor=0)
    assert result["city"] == "Beijing"
    assert result["units"] == "metric"
    assert len(attempts) == 3


def test_get_weather_cache_and_rate_limit(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "dummy-key")
    _cache.clear()
    _last_request_ts.clear()
    call_count = {"count": 0}

    def fake_get(url, params=None, timeout=None):
        call_count["count"] += 1
        return DummyResponse({"coord": {"lon": 1, "lat": 2}, "weather": [], "main": {}}, 200)

    monkeypatch.setattr("app.tools.weather_tool.requests.get", fake_get)
    first = get_weather("Beijing", cache_ttl=60, min_interval=10)
    assert first["from_cache"] is False
    assert call_count["count"] == 1

    second = get_weather("Beijing", cache_ttl=60, min_interval=10)
    assert second["from_cache"] is True
    assert second.get("rate_limited") is True
    assert call_count["count"] == 1

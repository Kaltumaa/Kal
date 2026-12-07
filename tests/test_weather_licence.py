"""Open-Meteo's free API is non-commercial: commercial use needs a paid key, and TALO never calls the free API then."""
import httpx
import pytest

from crop_pilot import config
from crop_pilot.core import weather_sources as ws


@pytest.fixture()
def keyless(monkeypatch):
    monkeypatch.setattr(config, "OPEN_METEO_API_KEY", "")
    monkeypatch.setattr(config, "OPEN_METEO_URL", "")
    monkeypatch.setattr(config, "COMMERCIAL_USE", False)


def test_free_plan_is_labelled_non_commercial(keyless):
    assert config.open_meteo_licence() == "free_noncommercial"
    assert config.open_meteo_url() == config.OPEN_METEO_FREE_URL
    assert "apikey" not in config.open_meteo_params({"latitude": 1})
    s = ws.status()
    assert "non-commercial" in s["primary"] and s["attribution"] == config.OPEN_METEO_ATTRIBUTION


def test_paid_key_uses_customer_host_and_sends_the_key(keyless, monkeypatch):
    monkeypatch.setattr(config, "OPEN_METEO_API_KEY", "k-123")
    assert config.open_meteo_licence() == "commercial"
    assert config.open_meteo_url() == config.OPEN_METEO_PAID_URL
    assert config.open_meteo_params({"latitude": 1})["apikey"] == "k-123"
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        return httpx.Response(200, json={"hourly": {"time": ["2026-10-15T06:00"], "precipitation": [0.0]}})
    ws.fetch_open_meteo(-1.29, 36.7, client=httpx.Client(transport=httpx.MockTransport(handler)))
    assert seen["url"].startswith(config.OPEN_METEO_PAID_URL) and "apikey=k-123" in seen["url"]


def test_commercial_mode_without_key_never_calls_the_free_api(keyless, monkeypatch, temp_db):
    monkeypatch.setattr(config, "COMMERCIAL_USE", True)
    monkeypatch.setattr(config, "LIVE_WEATHER", True)
    monkeypatch.setattr(config, "VISUAL_CROSSING_API_KEY", "")
    assert config.open_meteo_licence() == "off" and ws.status()["attribution"] is None

    def boom(*a, **k):
        raise AssertionError("the free Open-Meteo API was called in commercial mode")
    monkeypatch.setattr(httpx.Client, "get", boom)
    with pytest.raises(ws.ProviderError):
        ws.fetch_open_meteo(-1.29, 36.7)
    out = ws.dual_forecast("RIRUTA", run_id="lic-1")
    assert "OPEN_METEO_API_KEY" in out["provider_errors"]["Open-Meteo"]
    assert out.get("ok") is False or out["agreement"] == "BASELINE_ONLY"

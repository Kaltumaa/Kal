"""Our own leaf classifier: off without a URL, asks each configured model, strips photo metadata, never raises."""
import io

from PIL import Image

from crop_pilot import config
from crop_pilot.fieldscan import plant_classifier as pc


def _jpeg_with_exif() -> bytes:
    img = Image.new("RGB", (64, 64), (40, 140, 60))
    exif = Image.Exif()
    exif[0x010F] = "PhoneMaker"          # Make tag; stands in for GPS and other metadata
    out = io.BytesIO()
    img.save(out, format="JPEG", exif=exif)
    return out.getvalue()


class _Resp:
    def __init__(self, status, data):
        self.status_code, self._data = status, data

    def json(self):
        return self._data


def test_off_without_url(temp_db, monkeypatch):
    monkeypatch.setattr(pc, "_test_post", None)
    monkeypatch.setattr(config, "PLANT_CLASSIFIER_URL", "")
    assert pc.status()["enabled"] is False
    assert pc.classify(_jpeg_with_exif()) is None


def test_asks_each_model_and_strips_metadata(temp_db, monkeypatch):
    calls = []

    def fake_post(url, params, files, timeout):
        calls.append((url, params["model"]))
        sent = files["file"][1]
        assert b"PhoneMaker" not in sent                      # EXIF removed before the photo leaves the server
        return _Resp(200, {"prediction": "Corn_(maize)___Common_rust_", "confidence": 0.8766,
                           "top": [{"label": "Corn_(maize)___Common_rust_", "confidence": 0.8766},
                                   {"label": "Corn_(maize)___Northern_Leaf_Blight", "confidence": 0.05}]})

    monkeypatch.setattr(pc, "_test_post", fake_post)
    monkeypatch.setattr(config, "PLANT_CLASSIFIER_URL", "http://classifier.test")
    monkeypatch.setattr(config, "PLANT_CLASSIFIER_MODELS", "plantvillage,plantdoc")
    out = pc.classify(_jpeg_with_exif())
    assert [m for _, m in calls] == ["plantvillage", "plantdoc"]
    assert all(u == "http://classifier.test/predict" for u, _ in calls)
    assert out[0]["label"] == "Corn (maize) · Common rust"
    assert out[0]["confidence"] == 0.877 and out[0]["status"] == "ok"
    assert out[0]["top"][1]["label"] == "Corn (maize) · Northern Leaf Blight"


def test_errors_are_reported_not_raised(temp_db, monkeypatch):
    monkeypatch.setattr(pc, "_test_post", lambda *a, **k: _Resp(503, {"detail": "model not ready yet"}))
    monkeypatch.setattr(config, "PLANT_CLASSIFIER_MODELS", "plantvillage")
    out = pc.classify(_jpeg_with_exif())
    assert out[0]["status"] == "error" and "503" in out[0]["error"]
    bad = pc.classify(b"not an image")
    assert bad[0]["status"] == "error" and "could not be prepared" in bad[0]["error"]

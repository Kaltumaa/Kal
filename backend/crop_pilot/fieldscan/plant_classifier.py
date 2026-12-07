"""Optional opinion on a leaf photo from our own trained classifier (PlantVillage / PlantDoc models).

Our classifier runs as its own small web service (FastAPI, `plant-classifier/` on the AWS server):
    POST {PLANT_CLASSIFIER_URL}/predict?model=plantvillage&top=3     multipart form, field "file"
    -> {"prediction": "Tomato___Early_blight", "confidence": 0.87, "top": [...]}
Off unless PLANT_CLASSIFIER_URL is set.

Honesty rules, the same as for DeepLeaf: the answer is shown to the officer only, labelled with the model it came
from and its confidence, and it never changes a Plant/Spray/Hold verdict or reaches a farmer unless the officer
puts it in a signed message. The PlantVillage model was trained on lab photos of single leaves on plain
backgrounds (99.5% on that test set), so it is much less sure on real field photos; the officer is told so.
Privacy: the photo is re-encoded first, which drops EXIF (including GPS). No farmer id is sent.
"""
from __future__ import annotations

import io
import time

import httpx
from PIL import Image, UnidentifiedImageError

from crop_pilot import config
from crop_pilot.core import sanitizer, telemetry

PROVIDER = "plant-classifier"
MODEL_NOTES = {
    "plantvillage": "trained on lab photos of single leaves (PlantVillage, 38 classes); less reliable on field photos",
    "plantdoc": "trained on real field photos (PlantDoc, 28 classes); 65.7% on its test set",
}

_test_post = None            # tests inject a fake httpx.post here


def models() -> list[str]:
    return [m.strip().lower() for m in config.PLANT_CLASSIFIER_MODELS.split(",") if m.strip()]


def status() -> dict:
    if _test_post is not None:
        return {"enabled": True, "reason": "test client", "models": models()}
    if not config.PLANT_CLASSIFIER_URL:
        return {"enabled": False, "reason": "PLANT_CLASSIFIER_URL is not set", "models": models()}
    return {"enabled": True, "reason": f"{config.PLANT_CLASSIFIER_URL} · models {', '.join(models())}",
            "models": models()}


def pretty(label: str) -> str:
    """'Tomato___Early_blight' -> 'Tomato · Early blight'; 'Corn_(maize)___healthy' -> 'Corn (maize) · healthy'."""
    crop, _, condition = (label or "").partition("___")
    crop = crop.replace("_", " ").replace(",", ", ").strip()
    condition = condition.replace("_", " ").strip()
    return f"{crop} · {condition}" if condition else crop


def _clean_jpeg(raw: bytes) -> bytes:
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    img.thumbnail((1024, 1024))
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=88)
    return out.getvalue()


def classify(raw: bytes, run_id: str | None = None) -> list[dict] | None:
    """Each configured model's top answers for the officer, or None when the classifier is off. Never raises."""
    if not status()["enabled"]:
        return None
    try:
        jpeg = _clean_jpeg(raw)
    except (UnidentifiedImageError, OSError) as exc:
        return [{"provider": PROVIDER, "model": m, "note": MODEL_NOTES.get(m, ""), "status": "error", "label": None,
                 "confidence": None, "top": [], "error": f"Photo could not be prepared: {str(exc)[:120]}"}
                for m in models()]
    return [_one(jpeg, m, run_id) for m in models()]


def _one(jpeg: bytes, model: str, run_id: str | None = None) -> dict:
    raw = jpeg
    out = {"provider": PROVIDER, "model": model, "note": MODEL_NOTES.get(model, ""), "status": "ok",
           "prediction": None, "label": None, "confidence": None, "top": [], "error": None}
    started = time.perf_counter()
    try:
        post = _test_post or httpx.post
        r = post(f"{config.PLANT_CLASSIFIER_URL.rstrip('/')}/predict", params={"model": model, "top": 3},
                 files={"file": ("leaf.jpg", jpeg, "image/jpeg")}, timeout=config.PLANT_CLASSIFIER_TIMEOUT_S)
        if r.status_code >= 400:
            raise RuntimeError(f"classifier answered HTTP {r.status_code}")
        data = r.json()
        top = []
        for item in (data.get("top") or [])[:3]:
            name = item.get("label") or item.get("class") or item.get("prediction") or ""
            conf = item.get("confidence", item.get("prob"))
            name, _ = sanitizer.scrub_free_text(str(name), 120)
            top.append({"label": pretty(name), "confidence": round(float(conf), 3) if conf is not None else None})
        pred, _ = sanitizer.scrub_free_text(str(data.get("prediction") or ""), 120)
        conf = data.get("confidence")
        out |= {"prediction": pred, "label": pretty(pred),
                "confidence": round(float(conf), 3) if conf is not None else None, "top": top}
    except Exception as exc:  # noqa: BLE001 - network, model not ready, bad JSON: the local scan still stands
        out |= {"status": "error", "error": f"Classifier unavailable: {type(exc).__name__}: {str(exc)[:160]}"}
    latency = (time.perf_counter() - started) * 1000
    telemetry.record(run_id or f"classifier-{int(time.time() * 1000)}", PROVIDER, f"predict:{model}", {"bytes": len(raw)},
                     {k: out[k] for k in ("status", "label", "confidence", "error")}, latency_ms=latency,
                     status="ok" if out["status"] == "ok" else "error")
    return out | {"latency_ms": round(latency)}

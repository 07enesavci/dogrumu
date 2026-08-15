"""Eğitilmiş sınıflandırıcıyı yükler ve metni skorlar.

Nazik bozulma: model henüz eğitilmemişse analyze() available=False döner,
scanner ML olmadan çalışmaya devam eder. ML destekleyici sinyaldir —
puanı sınırlı tutulur (tek başına karar verici değil).
"""
from __future__ import annotations

from pathlib import Path

from backend.findings import AnalyzerResult, Finding

NAME = "ml"
DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[2] / "data" / "model.pkl"
THRESHOLD = 0.5
# Bir haber değerlendirmesi anlamlı olsun diye asgari metin. Çok kısa metinde
# (birkaç kelimelik konuşma) model güvenilmez tahmin yapıyor — o yüzden atla.
MIN_WORDS = 6
# ML burada güvenilir bir sinyal: gerçek haberde ~%0, dezenformasyonda ~%90+
# olasılık veriyor. Bu yüzden yüksek-güvenli tek ML bulgusu 'şüpheli' eşiğine
# (25) ulaşabilmeli — 35 tavanıyla %72+ olasılık şüpheli, düşük olasılık zararsız.
MAX_POINTS = 35

_CACHE: dict[str, object] = {}


def load_model(model_path: Path | str = DEFAULT_MODEL_PATH):
    path = Path(model_path)
    key = str(path)
    if key in _CACHE:
        return _CACHE[key]
    if not path.exists():
        return None
    try:
        import joblib
        model = joblib.load(path)
        _CACHE[key] = model
        return model
    except Exception:
        return None


def analyze(text: str, url: str | None = None, model=None,
            model_path: Path | str = DEFAULT_MODEL_PATH) -> AnalyzerResult:
    if not text or not text.strip():
        return AnalyzerResult(name=NAME, available=False)

    # Çok kısa metinde ML güvenilmez -> atla (yanlış pozitifi önler)
    if len(text.split()) < MIN_WORDS:
        return AnalyzerResult(name=NAME, available=False)

    if model is None:
        model = load_model(model_path)
    if model is None:
        return AnalyzerResult(name=NAME, available=False)

    prob = float(model.predict_proba([text])[0][1])
    result = AnalyzerResult(name=NAME, available=True)
    if prob >= THRESHOLD:
        points = round(prob * MAX_POINTS)
        result.findings.append(
            Finding("ml_dezenformasyon",
                    f"Makine öğrenmesi modeli bu metni %{round(prob * 100)} "
                    "olasılıkla dezenformasyon üslubunda değerlendiriyor",
                    points)
        )
    return result

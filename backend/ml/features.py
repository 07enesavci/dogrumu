"""ML sınıflandırıcısı için sayısal üslup özellikleri.

Kural-tabanlı analizörden ayrı: bunlar modelin öğrenebileceği düz sayılar.
feature_vector() sırası FEATURE_NAMES ile birebir uyuşur (eğitim ve tahmin
aynı olmalı).
"""
from __future__ import annotations

import re

from backend.analyzers.text_features import ANONYMOUS, CLICKBAIT, SHARE_BAIT
from backend.textnorm import normalize

_WORD = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü]+")

# ASCII-normalize edilmiş kalıplar (hem Türkçe hem karaktersiz yazımı sayar).
_CLICKBAIT_N = [normalize(p) for p in CLICKBAIT]
_SHARE_BAIT_N = [normalize(p) for p in SHARE_BAIT]
_ANONYMOUS_N = [normalize(p) for p in ANONYMOUS]


def _count_phrases(norm: str, phrases: list[str]) -> int:
    return sum(norm.count(p) for p in phrases)


def features_dict(text: str) -> dict[str, float]:
    low = normalize(text)
    words = [w for w in _WORD.findall(text) if len(w) >= 3]
    n = len(words) or 1
    caps = sum(1 for w in words if w.isupper())

    return {
        "text_length": len(text),
        "word_count": len(words),
        "caps_ratio": round(caps / n, 4),
        "exclaim_count": text.count("!"),
        "question_count": text.count("?"),
        "multi_punct": len(re.findall(r"[!?]{2,}", text)),
        "clickbait_hits": _count_phrases(low, _CLICKBAIT_N),
        "sharebait_hits": _count_phrases(low, _SHARE_BAIT_N),
        "anonymous_hits": _count_phrases(low, _ANONYMOUS_N),
        "avg_word_len": round(sum(len(w) for w in words) / n, 4),
        "digit_ratio": round(sum(c.isdigit() for c in text) / (len(text) or 1), 4),
    }


FEATURE_NAMES = list(features_dict("örnek").keys())


def feature_vector(text: str) -> list[float]:
    if not text or not text.strip():
        return [0.0] * len(FEATURE_NAMES)
    d = features_dict(text)
    return [float(d[name]) for name in FEATURE_NAMES]

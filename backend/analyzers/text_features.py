"""Metnin üslup/dil analizi. Ağ yok, anahtar yok.

Dezenformasyon ve tıklama-tuzağı içeriğinin sık sergilediği yüzeysel dil
sinyallerini arar: sansasyon, aciliyet, isimsiz kaynak, aşırı noktalama.
Bunlar 'yalan' kanıtı değil, güvenilirliği düşüren işaretlerdir.
"""
from __future__ import annotations

import re

from backend.findings import AnalyzerResult, Finding
from backend.textnorm import normalize

NAME = "text_features"

# Tıklama-tuzağı / sansasyon kalıpları (Türkçe).
CLICKBAIT = [
    "şok", "inanamayacaksınız", "inanamadı", "bomba", "olay", "çıldırttı",
    "gördüğünüze inanamayacaksınız", "herkesi şaşırttı", "sır ifşa",
    "bunu sakın", "işte o an", "dumur", "mest etti", "ağızları açık bıraktı",
]

# Paylaşıma zorlayan / aciliyet dili.
SHARE_BAIT = [
    "hemen paylaş", "silinmeden önce", "herkes bilmeli", "yayın kaldırılmadan",
    "paylaşmadan geçme", "duyurun", "sessiz kalmayın", "hemen izleyin",
]

# İsimsiz / doğrulanamaz / kaçamak kaynak ifadeleri.
# NOT: "bilim insanları", "uzmanlar", "araştırmalar gösteriyor" gibi ifadeler
# gerçek bilim/haber metinlerinde de sık geçtiği için ÇIKARILDI — yalnızca
# somut kaynağı gizleyen kaçamak kalıpları tutuyoruz (yanlış pozitifi önler).
ANONYMOUS = [
    "bir uzmana göre", "bir kaynağa göre", "iddialara göre", "söylentilere göre",
    "duyumlara göre", "herkesin bildiği gibi", "adı açıklanmayan", "kulislerde",
    "bir yetkiliye göre", "sızan bilgilere göre",
]

_WORD = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü]+")

# Kalıpları bir kez ASCII-normalize et; eşleşmeyi normalize metinde yap, böylece
# hem "hemen paylaş" hem "hemen paylas" yakalanır.
_CLICKBAIT_N = [normalize(p) for p in CLICKBAIT]
_SHARE_BAIT_N = [normalize(p) for p in SHARE_BAIT]
_ANONYMOUS_N = [normalize(p) for p in ANONYMOUS]


def _contains_any(norm_text: str, norm_phrases: list[str]) -> bool:
    return any(p in norm_text for p in norm_phrases)


def analyze(text: str, url: str | None = None) -> AnalyzerResult:
    if not text or not text.strip():
        return AnalyzerResult(name=NAME, available=False)

    result = AnalyzerResult(name=NAME)
    norm = normalize(text)

    if _contains_any(norm, _CLICKBAIT_N):
        result.findings.append(
            Finding("clickbait", "Tıklama-tuzağı / sansasyonel dil kullanılıyor", 20)
        )

    if _contains_any(norm, _SHARE_BAIT_N):
        result.findings.append(
            Finding("share_bait", "Aciliyet ve 'hemen paylaş' baskısı içeriyor", 20)
        )

    if _contains_any(norm, _ANONYMOUS_N):
        result.findings.append(
            Finding("anonymous_source", "İsimsiz / doğrulanamaz kaynağa dayanıyor", 15)
        )

    # Aşırı büyük harf: uzun kelimelerin çoğu tamamen büyükse.
    words = [w for w in _WORD.findall(text) if len(w) >= 3]
    if words:
        caps = sum(1 for w in words if w.isupper())
        if caps / len(words) > 0.3 and caps >= 3:
            result.findings.append(
                Finding("excessive_caps", "Aşırı BÜYÜK HARF kullanımı (bağırma)", 15)
            )

    # Aşırı noktalama: çok sayıda ardışık ! veya ?
    if len(re.findall(r"[!?]{2,}", text)) >= 2:
        result.findings.append(
            Finding("excessive_punct", "Aşırı ünlem/soru işareti (!!! ???)", 10)
        )

    return result

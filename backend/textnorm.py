"""Türkçe metin normalleştirme — ASCII-tolerans için.

Kullanıcılar sık sık Türkçe karakter kullanmadan yazar ("hemen paylas", "sok").
Kalıp eşleşmelerini bu normalleştirilmiş biçim üzerinden yaparak hem düzgün
Türkçe hem ASCII yazımı yakalarız.
"""
from __future__ import annotations

# Türkçe -> ASCII karşılıkları (küçük harfe çevrildikten sonra uygulanır).
_FOLD = str.maketrans({
    "ş": "s", "ğ": "g", "ı": "i", "ö": "o", "ç": "c", "ü": "u", "â": "a",
    "î": "i", "û": "u",
})


def normalize(text: str) -> str:
    # Türkçe büyük 'İ' küçük harfe düzgün insin diye önce özel çevrim.
    text = text.replace("İ", "i").replace("I", "ı")
    return text.lower().translate(_FOLD)

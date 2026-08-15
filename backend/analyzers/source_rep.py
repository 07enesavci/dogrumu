"""Kaynak (yayıncı) itibar analizi. URL verildiğinde çalışır.

`evaluate` saf mantığı tutar (sentetik girdilerle test edilir); `analyze` ağ
üzerinden bir SourceInfo toplayıp ona devreder. Ağ hataları nazikçe
available=False'a düşer, taramayı bozmaz.
"""
from __future__ import annotations

import socket
import ssl
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse

import tldextract

from backend.findings import AnalyzerResult, Finding

NAME = "source_rep"

VERY_NEW_DAYS = 90

SUSPICIOUS_TLDS = {"tk", "ml", "ga", "cf", "gq", "xyz", "top", "click", "info"}

# Türkiye ve dünyadan tanınmış, kurumsal haber kaynakları (örnek liste —
# genişletilebilir). Bunlar itibar sinyali; kesin doğruluk garantisi değil.
RELIABLE = {
    "aa.com.tr", "trthaber.com", "hurriyet.com.tr", "milliyet.com.tr",
    "sozcu.com.tr", "sabah.com.tr", "ntv.com.tr", "cnnturk.com",
    "haberturk.com", "bbc.com", "bbc.co.uk", "reuters.com", "apnews.com",
    "dw.com", "aljazeera.com", "nytimes.com", "theguardian.com",
}

# Bilinen dezenformasyon / uydurma-haber siteleri (örnek — genişletilebilir).
UNRELIABLE = {
    "sahtehaber.example", "yalanhaber.example",
}


@dataclass
class SourceInfo:
    url: str | None
    registered: str = ""          # kayıtlı alan adı (aa.com.tr)
    age_days: int | None = None   # whois yaşı; bilinmiyorsa None
    has_https: bool = True
    reliable: bool = False
    unreliable: bool = False


def evaluate(info: SourceInfo) -> AnalyzerResult:
    if not info.url:
        return AnalyzerResult(name=NAME, available=False)

    result = AnalyzerResult(name=NAME)

    if info.unreliable:
        result.findings.append(
            Finding("known_unreliable",
                    "Kaynak, bilinen bir dezenformasyon/uydurma-haber sitesi", 50)
        )
        return result   # bilinen kötü kaynak: tek başına belirleyici

    if info.reliable:
        return result    # tanınmış kurumsal kaynak: itibar sinyali temiz

    ext = tldextract.extract(info.registered or (urlparse(info.url).hostname or ""))
    if ext.suffix and ext.suffix.split(".")[-1] in SUSPICIOUS_TLDS:
        result.findings.append(
            Finding("suspicious_tld", f"'.{ext.suffix}' uzantısı haber sitesi için sıra dışı", 15)
        )

    if info.age_days is not None and info.age_days < VERY_NEW_DAYS:
        result.findings.append(
            Finding("very_new_domain",
                    f"Alan adı {info.age_days} gün önce kaydedilmiş (çok yeni kaynak)", 20)
        )

    if not info.has_https:
        result.findings.append(
            Finding("no_https", "Site güvenli bağlantı (HTTPS) kullanmıyor", 10)
        )

    return result


# --- ağ toplama ---

def _domain_age_days(host: str) -> int | None:
    try:
        import contextlib
        import io
        import whois
        with contextlib.redirect_stderr(io.StringIO()):
            data = whois.whois(host)
        created = data.creation_date
        if isinstance(created, list):
            created = created[0]
        if not isinstance(created, datetime):
            return None
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - created).days
    except Exception:
        return None


def _has_https(host: str, timeout: float = 5.0) -> bool:
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                return bool(ssock.getpeercert())
    except Exception:
        return False


def analyze(text: str, url: str | None = None) -> AnalyzerResult:
    if not url:
        return AnalyzerResult(name=NAME, available=False)

    parsed = urlparse(url if "://" in url else "http://" + url)
    host = (parsed.hostname or "").lower()
    registered = tldextract.extract(host).top_domain_under_public_suffix

    info = SourceInfo(
        url=url,
        registered=registered,
        age_days=_domain_age_days(host),
        has_https=_has_https(host),
        reliable=registered in RELIABLE,
        unreliable=registered in UNRELIABLE,
    )
    return evaluate(info)

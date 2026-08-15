"""Tarama orkestratörü: analizörleri çalıştırır, 0-100 güvenilirlik-riski toplar.

Analizörler enjekte edilebilir (varsayılan: yerleşik set), böylece skorlama
mantığı ağa dokunmadan test edilir. Çöken veya erişilemez bir analizör
taramayı bozmaz; kaydedilir ve atlanır.

Yüksek puan = daha az güvenilir. Verdict: güvenilir / şüpheli / güvenilmez.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from backend.analyzers import llm_claims, source_rep, text_features
from backend.findings import AnalyzerResult, Finding
from backend.ml import model as ml_model

Analyzer = Callable[..., AnalyzerResult]

DEFAULT_ANALYZERS: list[Analyzer] = [
    text_features.analyze,
    source_rep.analyze,
    ml_model.analyze,
    llm_claims.analyze,   # opsiyonel: ANTHROPIC_API_KEY yoksa nazikçe atlanır
]

SUPHELI_AT = 25
GUVENILMEZ_AT = 60


@dataclass
class ScanReport:
    text_len: int
    score: int                                  # 0-100 (yüksek = riskli)
    verdict: str                                # güvenilir | şüpheli | güvenilmez
    flags: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    unavailable: list[str] = field(default_factory=list)
    url: str | None = None


def _verdict(score: int) -> str:
    if score >= GUVENILMEZ_AT:
        return "güvenilmez"
    if score >= SUPHELI_AT:
        return "şüpheli"
    return "güvenilir"


def scan(text: str, url: str | None = None,
         analyzers: list[Analyzer] | None = None) -> ScanReport:
    analyzers = analyzers if analyzers is not None else DEFAULT_ANALYZERS

    findings: list[Finding] = []
    unavailable: list[str] = []

    for run in analyzers:
        try:
            result = run(text, url=url)
        except Exception:
            unavailable.append(getattr(run, "__name__", "bilinmeyen"))
            continue
        if not result.available:
            unavailable.append(result.name)
        findings.extend(result.findings)

    score = min(sum(f.points for f in findings), 100)
    return ScanReport(
        text_len=len(text or ""),
        score=score,
        verdict=_verdict(score),
        flags=[f.message for f in findings],
        findings=findings,
        unavailable=unavailable,
        url=url,
    )

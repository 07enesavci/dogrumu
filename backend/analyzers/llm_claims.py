"""Opsiyonel LLM iddia analizi (Anthropic Claude).

Metindeki doğrulanabilir iddiaları çıkarır ve LLM'e "bunlar şüpheli mi,
doğrulanabilir mi" diye sordurur. Anahtar (ANTHROPIC_API_KEY) veya SDK yoksa
nazikçe available=False'a düşer — tıpkı diğer opsiyonel katmanlar gibi.

Saf `evaluate` LLM yanıtını (dict) bulgulara çevirir ve birim-testlidir;
`analyze` gerçek API çağrısını yapar.
"""
from __future__ import annotations

import os

from backend.findings import AnalyzerResult, Finding

NAME = "llm_claims"
THRESHOLD = 50
MAX_POINTS = 30
MODEL = "claude-opus-5"

_SYSTEM = (
    "Sen bir haber güvenilirlik analistisin. Sana verilen Türkçe metindeki "
    "doğrulanabilir iddiaları değerlendir. 'Gerçek/sahte' kesin hükmü VERME; "
    "yalnızca iddiaların ne kadar şüpheli/doğrulanamaz olduğunu ölç. "
    "Çıktı: 0-100 arası bir risk puanı ve kısa Türkçe gerekçeler."
)

_SCHEMA = {
    "type": "object",
    "properties": {
        "risk": {"type": "integer"},
        "reasons": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["risk", "reasons"],
    "additionalProperties": False,
}


def evaluate(data: dict | None) -> AnalyzerResult:
    """LLM yanıtını (dict) bulgulara çevirir. data None ya da bozuksa unavailable."""
    if not isinstance(data, dict) or "risk" not in data:
        return AnalyzerResult(name=NAME, available=False)

    result = AnalyzerResult(name=NAME, available=True)
    risk = int(data["risk"])
    if risk >= THRESHOLD:
        reasons = data.get("reasons") or []
        detay = "; ".join(str(r) for r in reasons[:4]) if reasons else "belirtilmedi"
        points = round(risk / 100 * MAX_POINTS)
        result.findings.append(
            Finding("llm_claim_risk",
                    f"Yapay zeka iddia analizi metni %{risk} şüpheli buldu: {detay}",
                    points)
        )
    return result


def analyze(text: str, url: str | None = None) -> AnalyzerResult:
    if not text or not text.strip():
        return AnalyzerResult(name=NAME, available=False)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return AnalyzerResult(name=NAME, available=False)

    try:
        import anthropic
        client = anthropic.Anthropic()
        resp = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=_SYSTEM,
            output_config={"format": {"type": "json_schema", "schema": _SCHEMA}},
            messages=[{"role": "user", "content": text[:8000]}],
        )
        import json
        raw = next((b.text for b in resp.content if b.type == "text"), "")
        data = json.loads(raw)
    except Exception:
        return AnalyzerResult(name=NAME, available=False)

    return evaluate(data)

"""FastAPI servisi: tarayıcıyı HTTP üzerinden sunar.

POST /analyze {"text": "...", "url": "..."} -> tam ScanReport JSON.
scan fonksiyonu bir bağımlılık üzerinden enjekte edilir, böylece testler ağa
dokunmadan onu değiştirebilir.

    uvicorn backend.api:app --reload
"""
from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, model_validator

from backend.scanner import ScanReport, scan

app = FastAPI(title="DoğruMu", version="0.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


def get_scan() -> Callable[..., ScanReport]:
    return scan


class AnalyzeRequest(BaseModel):
    text: str = ""
    url: str | None = None

    @model_validator(mode="after")
    def not_all_blank(self):
        if not (self.text or "").strip() and not (self.url or "").strip():
            raise ValueError("metin veya url gerekli")
        return self


class FindingOut(BaseModel):
    code: str
    message: str
    points: int


class AnalyzeResponse(BaseModel):
    score: int
    verdict: str
    flags: list[str]
    findings: list[FindingOut]
    unavailable: list[str]
    url: str | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest,
            run: Callable[..., ScanReport] = Depends(get_scan)) -> AnalyzeResponse:
    report = run(req.text, url=req.url)
    return AnalyzeResponse(
        score=report.score,
        verdict=report.verdict,
        flags=report.flags,
        findings=[FindingOut(code=f.code, message=f.message, points=f.points)
                  for f in report.findings],
        unavailable=report.unavailable,
        url=report.url,
    )

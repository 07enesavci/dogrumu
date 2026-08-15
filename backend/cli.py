"""Komut satırı girişi: dogrumu "<metin>"  veya  dogrumu --url <url>.

scanner.scan üstünde ince bir sarmalayıcı; format_report bir ScanReport'u
metin olarak render eder.
"""
from __future__ import annotations

import argparse
import sys

from backend.scanner import ScanReport, scan

_COLORS = {"güvenilir": "\033[92m", "şüpheli": "\033[93m", "güvenilmez": "\033[91m"}
_RESET = "\033[0m"
_LABEL = {"güvenilir": "GÜVENİLİR", "şüpheli": "ŞÜPHELİ", "güvenilmez": "GÜVENİLMEZ"}


def format_report(report: ScanReport, color: bool = True) -> str:
    verdict = _LABEL.get(report.verdict, report.verdict.upper())
    if color:
        verdict = f"{_COLORS.get(report.verdict, '')}{verdict}{_RESET}"

    lines = [f"Sonuç   : {verdict}  (risk puanı {report.score}/100)"]
    if report.url:
        lines.insert(0, f"URL     : {report.url}")

    if report.flags:
        lines.append("Uyarılar:")
        lines.extend(f"  - {flag}" for flag in report.flags)
    else:
        lines.append("Uyarılar: yok")

    if report.unavailable:
        lines.append(f"Not: {', '.join(report.unavailable)} kontrol edilemedi (veri yok)")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dogrumu", description="Sahte haber / dezenformasyon güvenilirlik dedektörü")
    parser.add_argument("text", nargs="?", default="", help="analiz edilecek haber metni")
    parser.add_argument("--url", help="haber URL'si (opsiyonel)")
    parser.add_argument("--no-color", action="store_true", help="renkli çıktıyı kapat")
    args = parser.parse_args(argv)

    if not args.text and not args.url:
        parser.error("bir metin veya --url ver")

    report = scan(args.text, url=args.url)
    print(format_report(report, color=not args.no_color))
    return 0 if report.verdict == "güvenilir" else 1


if __name__ == "__main__":
    sys.exit(main())

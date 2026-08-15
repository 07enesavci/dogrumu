from backend.cli import format_report
from backend.scanner import ScanReport


def test_format_shows_verdict_score_and_flags():
    report = ScanReport(
        text_len=100, score=55, verdict="güvenilmez",
        flags=["Tıklama-tuzağı / sansasyonel dil kullanılıyor"],
    )
    text = format_report(report, color=False)
    assert "55" in text
    assert "GÜVENİLMEZ" in text
    assert "sansasyonel" in text


def test_format_reliable_report():
    report = ScanReport(text_len=50, score=0, verdict="güvenilir")
    text = format_report(report, color=False)
    assert "GÜVENİLİR" in text
    assert "yok" in text.lower()


def test_format_notes_unavailable():
    report = ScanReport(text_len=50, score=0, verdict="güvenilir",
                        unavailable=["source_rep"])
    text = format_report(report, color=False)
    assert "source_rep" in text

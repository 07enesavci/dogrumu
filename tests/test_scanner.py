from backend.findings import AnalyzerResult, Finding
from backend.scanner import scan


def fake(name, findings, available=True):
    def _run(text, url=None):
        return AnalyzerResult(name=name, findings=findings, available=available)
    return _run


def test_clean_text_is_reliable():
    report = scan("düz haber", analyzers=[fake("a", [])])
    assert report.score == 0
    assert report.verdict == "güvenilir"
    assert report.flags == []


def test_points_sum_across_analyzers():
    a = fake("a", [Finding("x", "x mesaj", 20)])
    b = fake("b", [Finding("y", "y mesaj", 15)])
    report = scan("metin", analyzers=[a, b])
    assert report.score == 35
    assert report.verdict == "şüpheli"


def test_high_score_is_unreliable():
    a = fake("a", [Finding("x", "kötü", 70)])
    report = scan("metin", analyzers=[a])
    assert report.verdict == "güvenilmez"


def test_score_clamped_to_100():
    a = fake("a", [Finding("x", "a", 80), Finding("y", "b", 80)])
    report = scan("metin", analyzers=[a])
    assert report.score == 100


def test_unavailable_analyzer_recorded_and_ignored():
    a = fake("a", [], available=False)
    b = fake("b", [Finding("y", "m", 10)])
    report = scan("metin", analyzers=[a, b])
    assert "a" in report.unavailable
    assert report.score == 10


def test_crashing_analyzer_does_not_break_scan():
    def boom(text, url=None):
        raise RuntimeError("patladı")
    b = fake("b", [Finding("y", "m", 10)])
    report = scan("metin", analyzers=[boom, b])
    assert report.score == 10


def test_url_passed_through_to_analyzers():
    seen = {}
    def spy(text, url=None):
        seen["url"] = url
        return AnalyzerResult(name="spy")
    scan("metin", url="http://x.com", analyzers=[spy])
    assert seen["url"] == "http://x.com"

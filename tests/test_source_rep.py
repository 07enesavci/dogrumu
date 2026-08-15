from backend.analyzers.source_rep import SourceInfo, evaluate


def codes(info):
    return {f.code for f in evaluate(info).findings}


def test_no_url_is_unavailable():
    result = evaluate(SourceInfo(url=None))
    assert result.available is False
    assert result.findings == []


def test_known_unreliable_source_flagged():
    info = SourceInfo(url="https://sahtehaber.example/yazi", registered="sahtehaber.example",
                      unreliable=True)
    assert "known_unreliable" in codes(info)


def test_known_reliable_source_not_flagged():
    info = SourceInfo(url="https://www.aa.com.tr/tr/x", registered="aa.com.tr",
                      reliable=True, has_https=True, age_days=4000)
    assert evaluate(info).findings == []


def test_very_new_domain_flagged():
    info = SourceInfo(url="http://x.tk", registered="x.tk", age_days=10)
    assert "very_new_domain" in codes(info)


def test_no_https_flagged():
    info = SourceInfo(url="http://x.com", registered="x.com", has_https=False, age_days=4000)
    assert "no_https" in codes(info)


def test_suspicious_tld_flagged():
    info = SourceInfo(url="http://haber.tk", registered="haber.tk", age_days=4000)
    assert "suspicious_tld" in codes(info)


def test_unknown_age_does_not_add_age_points():
    info = SourceInfo(url="https://x.com", registered="x.com", age_days=None, has_https=True)
    c = codes(info)
    assert "very_new_domain" not in c

from backend.analyzers.llm_claims import evaluate


def test_no_api_result_is_unavailable():
    # LLM çağrısı yapılmadıysa (anahtar yok) -> available=False
    result = evaluate(None)
    assert result.available is False
    assert result.findings == []


def test_high_risk_verdict_produces_finding():
    data = {
        "risk": 80,
        "reasons": ["Doğrulanamaz sağlık iddiası", "Kaynak gösterilmiyor"],
    }
    result = evaluate(data)
    codes = {f.code for f in result.findings}
    assert "llm_claim_risk" in codes
    assert result.available is True
    assert result.points > 0


def test_low_risk_verdict_no_finding():
    data = {"risk": 10, "reasons": []}
    result = evaluate(data)
    assert result.findings == []
    assert result.available is True


def test_reasons_included_in_message():
    data = {"risk": 70, "reasons": ["Çelişkili tarih bilgisi"]}
    result = evaluate(data)
    msg = " ".join(f.message for f in result.findings)
    assert "Çelişkili tarih bilgisi" in msg


def test_malformed_data_is_unavailable():
    # risk alanı yoksa güvenli tarafta kal -> unavailable
    result = evaluate({"reasons": ["x"]})
    assert result.available is False

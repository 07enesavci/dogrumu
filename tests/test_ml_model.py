from backend.ml.model import analyze


class FakeModel:
    def __init__(self, prob):
        self._prob = prob

    def predict_proba(self, X):
        return [[1 - self._prob, self._prob] for _ in X]


_UZUN = "bu uzunca bir haber metni ve yeterince kelime içeriyor ki değerlendirilsin"


def test_high_prob_produces_finding():
    result = analyze(_UZUN, model=FakeModel(0.9))
    assert "ml_dezenformasyon" in {f.code for f in result.findings}
    assert result.available is True


def test_low_prob_no_finding():
    result = analyze(_UZUN, model=FakeModel(0.1))
    assert result.findings == []
    assert result.available is True


def test_missing_model_unavailable():
    result = analyze("metin", model=None, model_path="/yok/model.pkl")
    assert result.available is False


def test_empty_text_unavailable():
    result = analyze("", model=FakeModel(0.9))
    assert result.available is False


def test_very_short_text_unavailable():
    # bir haber değerlendirmesi için çok kısa metin -> ML güvenilmez, atla
    result = analyze("normal bir cümle", model=FakeModel(0.9))
    assert result.available is False
    assert result.findings == []


def test_adequate_length_text_evaluated():
    uzun = "Merkez Bankası bugün faiz kararını açıkladı ve piyasalar tepki verdi"
    result = analyze(uzun, model=FakeModel(0.9))
    assert result.available is True

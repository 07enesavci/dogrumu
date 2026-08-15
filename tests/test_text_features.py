from backend.analyzers.text_features import analyze


def codes(text):
    return {f.code for f in analyze(text).findings}


def test_clickbait_words_flagged():
    assert "clickbait" in codes("ŞOK! Bu haberi görünce inanamayacaksınız")


def test_excessive_caps_flagged():
    assert "excessive_caps" in codes("BÜYÜK SKANDAL PATLADI HERKES BUNU KONUŞUYOR ACIL")


def test_excessive_punctuation_flagged():
    assert "excessive_punct" in codes("Bu doğru mu??? Gerçekten mi!!! İnanılmaz!!!")


def test_urgency_share_bait_flagged():
    assert "share_bait" in codes("Silinmeden önce hemen paylaşın, herkes bilmeli!")


def test_anonymous_source_flagged():
    assert "anonymous_source" in codes(
        "Bir uzmana göre bu ürün kanseri tamamen tedavi ediyor, bilim insanları şaşkın"
    )


def test_legit_scientist_mention_not_flagged():
    # meşru bilim haberi 'bilim insanları' geçebilir — tek başına bayrak değil
    assert "anonymous_source" not in codes(
        "Bilim insanları yeni gen tedavisinin klinik denemelerinde umut verici sonuç aldı"
    )
    assert "anonymous_source" not in codes(
        "Araştırmalar gösteriyor ki egzersiz kalp sağlığını iyileştiriyor"
    )


def test_ascii_written_turkish_still_flagged():
    # kullanıcı Türkçe karaktersiz yazsa da yakalanmalı
    assert "share_bait" in codes("Silinmeden once hemen paylasin, herkes bilmeli!")
    assert "anonymous_source" in codes("bir uzmana gore bu urun kanseri tedavi ediyor")


def test_neutral_text_has_no_findings():
    text = ("Merkez Bankası bugün faiz kararını açıkladı. Politika faizi yüzde "
            "45 seviyesinde sabit tutuldu. Karar piyasa beklentileriyle uyumluydu.")
    result = analyze(text)
    assert result.findings == []
    assert result.points == 0


def test_empty_text_is_unavailable():
    result = analyze("")
    assert result.available is False

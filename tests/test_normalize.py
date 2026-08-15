from backend.textnorm import normalize


def test_lowercases():
    assert normalize("ŞOK Haber") == "sok haber"


def test_turkish_chars_folded_to_ascii():
    assert normalize("şğıöçü ŞĞİÖÇÜ") == "sgiocu sgiocu"


def test_dotless_and_dotted_i():
    # hem 'i' hem 'ı' -> 'i'
    assert normalize("İZLE ızgara") == "izle izgara"


def test_already_ascii_unchanged():
    assert normalize("hemen paylas") == "hemen paylas"

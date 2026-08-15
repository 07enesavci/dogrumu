from backend.ml.features import FEATURE_NAMES, feature_vector, features_dict


def test_vector_matches_names_length():
    assert len(feature_vector("bir haber metni")) == len(FEATURE_NAMES)


def test_vector_all_numeric():
    assert all(isinstance(v, (int, float)) for v in feature_vector("ŞOK!!! haber"))


def test_caps_ratio_higher_for_shouting():
    low = features_dict("bugün hava güzel")["caps_ratio"]
    high = features_dict("BUGÜN BÜYÜK SKANDAL PATLADI")["caps_ratio"]
    assert high > low


def test_exclaim_count():
    assert features_dict("inanılmaz!!! gerçekten mi???")["exclaim_count"] >= 3


def test_clickbait_hits_counted():
    assert features_dict("şok haber, inanamayacaksınız, bomba gelişme")["clickbait_hits"] >= 2
    assert features_dict("merkez bankası faiz açıkladı")["clickbait_hits"] == 0


def test_empty_text_zero_vector():
    assert feature_vector("") == [0.0] * len(FEATURE_NAMES)

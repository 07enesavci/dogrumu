"""Eğitilmiş modelin öznitelik pipeline'ı.

Ham metnin iki görünümünü birleştirir:
  1. kelime n-gram TF-IDF — sözcük kalıplarını yakalar (sansasyon sözcükleri,
     konu kelimeleri), ve
  2. backend.ml.features'taki elle-tasarlanmış sayısal üslup özellikleri.

Her şey modül seviyesinde tanımlı (lambda yok) ki eğitilmiş pipeline
sorunsuz pickle'lansın. Girdi HAM METİN dizeleri, böylece eğitim ve tahmin
tek kod yolunu paylaşır.
"""
from __future__ import annotations

import numpy as np

from backend.ml.features import feature_vector


def texts_to_numeric(texts):
    return np.asarray([feature_vector(t) for t in texts], dtype=float)


def build_pipeline(estimator=None):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.pipeline import FeatureUnion, Pipeline
    from sklearn.preprocessing import FunctionTransformer, MaxAbsScaler

    if estimator is None:
        from sklearn.linear_model import LogisticRegression
        estimator = LogisticRegression(max_iter=1000, class_weight="balanced")

    word_tfidf = TfidfVectorizer(
        analyzer="word", ngram_range=(1, 2), min_df=1, max_features=20000,
        lowercase=True,
    )
    numeric = Pipeline([
        ("extract", FunctionTransformer(texts_to_numeric, validate=False)),
        ("scale", MaxAbsScaler()),
    ])

    features = FeatureUnion([("word", word_tfidf), ("numeric", numeric)])

    return Pipeline([
        ("features", features),
        ("densify", FunctionTransformer(_to_dense, validate=False)),
        ("clf", estimator),
    ])


def _to_dense(x):
    return x.toarray() if hasattr(x, "toarray") else x

"""Dezenformasyon üslup sınıflandırıcısını eğitir.

Veri: data/haber_labeled.csv (build_dataset ile üretilir).
Model: kelime TF-IDF + sayısal üslup özellikleri -> LogisticRegression.
Held-out değerlendirme (ROC-AUC + precision/recall), sonra data/model.pkl.

Çalıştır:
    python -m backend.ml.build_dataset --per-class 4000
    python -m backend.ml.train
"""
from __future__ import annotations

import csv
from pathlib import Path

from backend.ml.pipeline import build_pipeline

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "data" / "haber_labeled.csv"
MODEL_PATH = ROOT / "data" / "model.pkl"


def load_dataset() -> tuple[list[str], list[int]]:
    texts, labels = [], []
    with open(CSV_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            texts.append(row["text"])
            labels.append(int(row["label"]))
    return texts, labels


def main() -> None:
    from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
    from sklearn.model_selection import train_test_split
    import joblib

    X, y = load_dataset()
    print(f"veri: {sum(y)} sahte / {len(y) - sum(y)} gerçek")

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    model = build_pipeline()
    print("eğitiliyor (kelime TF-IDF + sayısal üslup)…")
    model.fit(X_tr, y_tr)

    proba = model.predict_proba(X_te)[:, 1]
    pred = (proba >= 0.5).astype(int)
    print(f"\nROC-AUC: {roc_auc_score(y_te, proba):.4f}\n")
    print(classification_report(y_te, pred, target_names=["gerçek", "sahte"]))
    print("karışıklık matrisi:")
    print(confusion_matrix(y_te, pred))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\nmodel kaydedildi -> {MODEL_PATH}")


if __name__ == "__main__":
    main()

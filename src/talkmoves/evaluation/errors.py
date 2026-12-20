"""Hata analizi: en sık karışıklıklar, örnek hatalar ve örnek türüne göre başarı."""

from __future__ import annotations

import numpy as np
import pandas as pd

from talkmoves.config import Config
from talkmoves.data import schema as s
from talkmoves.evaluation.metrics import summary_scores
from talkmoves.labels import STUDENT_MOVES, TEACHER_MOVES

_STUDENT_NAME = {m.id: m.name_tr for m in STUDENT_MOVES}
_TEACHER_NAME = {m.id: m.name_tr for m in TEACHER_MOVES}


def _shorten(text: str, max_chars: int) -> str:
    """Uzun metinleri tablo için kısaltır."""
    return text if len(text) <= max_chars else text[: max_chars - 1].rstrip() + "…"


def top_confusions(test: pd.DataFrame, predictions: pd.Series, k: int) -> pd.DataFrame:
    """En sık yapılan (gerçek -> tahmin) hata türleri."""
    wrong = test[s.LABEL].ne(predictions)
    counts = (
        pd.DataFrame({"gold": test.loc[wrong, s.LABEL], "pred": predictions[wrong]})
        .value_counts()
        .head(k)
        .reset_index(name="Hata sayısı")
    )
    counts["Tüm hatalardaki payı"] = counts["Hata sayısı"] / int(wrong.sum())
    counts.insert(0, "Gerçek etiket", counts.pop("gold").map(_STUDENT_NAME))
    counts.insert(1, "Tahmin", counts.pop("pred").map(_STUDENT_NAME))
    return counts


def error_examples(test: pd.DataFrame, predictions: pd.Series, config: Config) -> pd.DataFrame:
    """Her sık hata türünden, tohumla sabitlenmiş rastgele örnekler."""
    rng = np.random.default_rng(config.seed)
    wrong = test[test[s.LABEL].ne(predictions)].assign(pred=predictions)
    pairs = wrong[[s.LABEL, "pred"]].value_counts().head(config.errors.top_confusions).index

    samples = []
    for gold, pred in pairs:
        subset = wrong[wrong[s.LABEL].eq(gold) & wrong["pred"].eq(pred)]
        take = min(config.errors.examples_per_confusion, len(subset))
        samples.append(subset.iloc[np.sort(rng.choice(len(subset), size=take, replace=False))])
    chosen = pd.concat(samples)

    max_chars = config.errors.max_chars
    return pd.DataFrame(
        {
            "Ders": chosen[s.LESSON].to_numpy(),
            "Öğretmen (bağlam)": [_shorten(t, max_chars) for t in chosen[s.TEACHER_TEXT]],
            "Öğretmenin son hamlesi": chosen[s.TEACHER_LAST_MOVE].map(_TEACHER_NAME).to_numpy(),
            "Öğrenci cümlesi": [_shorten(t, max_chars) for t in chosen[s.STUDENT_TEXT]],
            "Gerçek etiket": chosen[s.LABEL].map(_STUDENT_NAME).to_numpy(),
            "Tahmin": chosen["pred"].map(_STUDENT_NAME).to_numpy(),
        }
    )


def _slices(test: pd.DataFrame) -> dict[str, pd.Series]:
    """Örnek türleri: hangi tür örneklerde modelin zorlandığını görmek için."""
    words = test[s.STUDENT_TEXT].str.split().str.len()
    missing = test[s.TEXT_MISSING].astype(bool)
    return {
        "Tümü": pd.Series(True, index=test.index),
        "Sıradaki ilk cümle (doğrudan yanıt)": test[s.POSITION_IN_RUN].eq(1),
        "Sıradaki sonraki cümleler": test[s.POSITION_IN_RUN].gt(1),
        "Metni eksik (sayısal yanıt)": missing,
        "1 kelime": words.eq(1) & ~missing,
        "2–5 kelime": words.between(2, 5),
        "6+ kelime": words.ge(6),
    }


def slice_scores(test: pd.DataFrame, predictions: dict[str, pd.Series]) -> pd.DataFrame:
    """Örnek türüne göre her koşulun macro-F1 ve doğruluk değeri."""
    rows = []
    for name, mask in _slices(test).items():
        row: dict[str, object] = {"Örnek türü": name, "Örnek sayısı": int(mask.sum())}
        for code, predicted in predictions.items():
            scores = summary_scores(test.loc[mask, s.LABEL], predicted[mask])
            row[f"{code} macro-F1"] = scores["macro_f1"]
            row[f"{code} doğruluk"] = scores["accuracy"]
        rows.append(row)
    return pd.DataFrame(rows)

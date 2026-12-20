"""Sınıflandırma ölçütleri.

Sınıflar dengesiz olduğu için ana ölçüt macro-F1'dir: her sınıfın F1'i eşit
ağırlıkla ortalanır, böylece sık görülen "hamle yok" sınıfı sonucu domine etmez.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from talkmoves.labels import STUDENT_IDS, STUDENT_MOVES


def confusion(y_true, y_pred) -> np.ndarray:
    """Satır = gerçek sınıf, sütun = tahmin; sınıf sırası sabittir."""
    return confusion_matrix(y_true, y_pred, labels=list(STUDENT_IDS))


def f1_from_confusion(matrix: np.ndarray) -> np.ndarray:
    """Karışıklık matris(ler)inden sınıf bazında F1.

    Son iki eksen (gerçek, tahmin) olmak üzere herhangi bir sayıda öndeki
    ekseni kabul eder; bootstrap'te binlerce matrisi tek seferde işler.
    """
    true_positive = np.diagonal(matrix, axis1=-2, axis2=-1).astype(float)
    predicted = matrix.sum(axis=-2)
    actual = matrix.sum(axis=-1)
    denominator = predicted + actual
    return np.divide(
        2 * true_positive, denominator, out=np.zeros_like(true_positive), where=denominator > 0
    )


def summary_scores(y_true, y_pred) -> dict[str, float]:
    """Koşul başına özet ölçütler."""
    matrix = confusion(y_true, y_pred)
    f1 = f1_from_confusion(matrix)
    support = matrix.sum(axis=1)
    return {
        "macro_f1": float(f1.mean()),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "weighted_f1": float((f1 * support).sum() / support.sum()),
    }


def per_class_scores(y_true, y_pred) -> pd.DataFrame:
    """Sınıf bazında precision, recall, F1 ve destek (örnek sayısı)."""
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=list(STUDENT_IDS), zero_division=0
    )
    return pd.DataFrame(
        {
            "Sınıf": [m.name_tr for m in STUDENT_MOVES],
            "Precision": precision,
            "Recall": recall,
            "F1": f1,
            "Destek": support,
        }
    )

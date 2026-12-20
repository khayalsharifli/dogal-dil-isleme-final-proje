"""Ders bazında (kümeli) bootstrap ile güven aralığı ve eşleştirilmiş karşılaştırma.

Aynı dersin cümleleri birbirinden bağımsız değildir; cümleleri tek tek yeniden
örneklemek belirsizliği olduğundan küçük gösterir. Bu yüzden yeniden örnekleme
birimi **derstir**: her tekrarda dersler yerine koyarak seçilir ve seçilen
derslerin bütün cümleleri birlikte gelir.

Hesap, ders başına karışıklık matrisleri üzerinden yapılır: bir tekrarın
karışıklık matrisi, seçilen derslerin matrislerinin toplamıdır. Böylece
binlerce tekrar için tahminleri yeniden puanlamaya gerek kalmaz.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from talkmoves.evaluation.metrics import f1_from_confusion
from talkmoves.labels import STUDENT_IDS


@dataclass(frozen=True)
class Interval:
    """Nokta tahmini ve güven aralığı."""

    estimate: float
    low: float
    high: float


def lesson_confusions(
    lessons: pd.Series, y_true: pd.Series, y_pred: pd.Series, lesson_order: list[str]
) -> np.ndarray:
    """Her ders için karışıklık matrisi: biçim (ders, sınıf, sınıf)."""
    n_classes = len(STUDENT_IDS)
    # Kodlar küçük tamsayı tipinde gelir; çarpımda taşmayı önlemek için genişletilir.
    lesson_index = pd.Categorical(lessons, categories=lesson_order).codes.astype(np.int64)
    if (lesson_index < 0).any():
        raise ValueError("Ders sırasında bulunmayan dersler var.")
    flat = (lesson_index * n_classes + np.asarray(y_true)) * n_classes + np.asarray(y_pred)
    counts = np.bincount(flat, minlength=len(lesson_order) * n_classes * n_classes)
    return counts.reshape(len(lesson_order), n_classes, n_classes)


def resample_weights(n_lessons: int, n_resamples: int, seed: int) -> np.ndarray:
    """Her tekrarda her dersin kaç kez seçildiği: biçim (tekrar, ders)."""
    rng = np.random.default_rng(seed)
    probabilities = np.full(n_lessons, 1.0 / n_lessons)
    return rng.multinomial(n_lessons, probabilities, size=n_resamples)


def macro_f1_samples(confusions: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Her bootstrap tekrarı için macro-F1."""
    resampled = np.einsum("rl,lij->rij", weights, confusions)
    return f1_from_confusion(resampled).mean(axis=-1)


def _interval(estimate: float, samples: np.ndarray, confidence: float) -> Interval:
    """Yüzdelik (percentile) yöntemiyle güven aralığı."""
    alpha = (1.0 - confidence) / 2.0
    low, high = np.quantile(samples, [alpha, 1.0 - alpha])
    return Interval(float(estimate), float(low), float(high))


def macro_f1_interval(confusions: np.ndarray, weights: np.ndarray, confidence: float) -> Interval:
    """Bir koşulun macro-F1'i ve güven aralığı."""
    estimate = f1_from_confusion(confusions.sum(axis=0)).mean()
    return _interval(estimate, macro_f1_samples(confusions, weights), confidence)


def paired_difference(
    confusions_a: np.ndarray, confusions_b: np.ndarray, weights: np.ndarray, confidence: float
) -> tuple[Interval, float]:
    """A − B macro-F1 farkı, güven aralığı ve iki yönlü bootstrap p-değeri.

    İki koşul aynı yeniden örneklemelerle (aynı `weights`) puanlanır; böylece
    fark, derslerin zorluğundan gelen ortak oynaklıktan arınır.
    """
    estimate = (
        f1_from_confusion(confusions_a.sum(axis=0)).mean()
        - f1_from_confusion(confusions_b.sum(axis=0)).mean()
    )
    samples = macro_f1_samples(confusions_a, weights) - macro_f1_samples(confusions_b, weights)
    # Farkın sıfırın öbür yanına düşme sıklığı; (+1) düzeltmesi p=0 raporlamayı önler.
    tail = min((samples <= 0).sum(), (samples >= 0).sum())
    p_value = min(1.0, 2.0 * (tail + 1) / (len(samples) + 1))
    return _interval(estimate, samples, confidence), float(p_value)

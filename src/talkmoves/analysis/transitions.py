"""Öğretmen hamlesi -> öğrenci hamlesi geçiş analizi.

Soru: öğretmenin son cümlesindeki hamle, öğrencinin hemen ardından gelen ilk
cümlesinin hamlesiyle ilişkili mi? Bunun için yalnızca "doğrudan yanıtlar"
(öğrenci sırasının ilk cümlesi) kullanılır ve analiz test kümesi dışındaki
(eğitim + doğrulama) derslerde yapılır.

Üretilenler:

* geçiş sayıları ve koşullu olasılıklar P(öğrenci hamlesi | öğretmen hamlesi),
* kaldıraç (lift) = P(öğrenci | öğretmen) / P(öğrenci): 1'den büyükse o
  öğretmen hamlesinden sonra o öğrenci hamlesi beklenenden sık görülür,
* ilişkinin gücü için Cramér V ve ders bazında bootstrap güven aralığı.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

from talkmoves.config import Config
from talkmoves.data import schema as s
from talkmoves.evaluation.bootstrap import Interval, resample_weights
from talkmoves.labels import STUDENT_IDS, STUDENT_MOVES, TEACHER_IDS, TEACHER_MOVES


@dataclass(frozen=True)
class TransitionResult:
    counts: pd.DataFrame  # satır: öğretmen hamlesi, sütun: öğrenci hamlesi
    probabilities: pd.DataFrame  # satır toplamı 1
    lift: pd.DataFrame
    chi2: float
    dof: int
    p_value: float
    cramers_v: Interval
    n_pairs: int
    n_lessons: int


def cramers_v(tables: np.ndarray) -> np.ndarray:
    """Cramér V; son iki eksen olasılık tablosudur (toplu hesap için vektörel)."""
    tables = tables.astype(float)
    total = tables.sum(axis=(-2, -1), keepdims=True)
    expected = tables.sum(axis=-1, keepdims=True) * tables.sum(axis=-2, keepdims=True) / total
    contribution = np.divide(
        (tables - expected) ** 2, expected, out=np.zeros_like(tables), where=expected > 0
    )
    chi2 = contribution.sum(axis=(-2, -1))
    # Yeniden örneklemede boş kalan satır/sütunlar serbestlik derecesine sayılmaz.
    rows = (tables.sum(axis=-1) > 0).sum(axis=-1)
    columns = (tables.sum(axis=-2) > 0).sum(axis=-1)
    scale = total[..., 0, 0] * np.maximum(np.minimum(rows, columns) - 1, 1)
    return np.sqrt(chi2 / scale)


def direct_responses(pairs: pd.DataFrame) -> pd.DataFrame:
    """Test dışı derslerdeki doğrudan yanıt çiftleri."""
    return pairs[pairs[s.SPLIT].ne(s.TEST) & pairs[s.POSITION_IN_RUN].eq(1)]


def analyze_transitions(pairs: pd.DataFrame, config: Config) -> TransitionResult:
    """Geçiş tablolarını ve ilişki ölçülerini hesaplar."""
    data = direct_responses(pairs)
    teacher_names = [m.name_tr for m in TEACHER_MOVES]
    student_names = [m.name_tr for m in STUDENT_MOVES]

    lessons = sorted(data[s.LESSON].unique())
    n_t, n_s = len(TEACHER_IDS), len(STUDENT_IDS)
    lesson_codes = pd.Categorical(data[s.LESSON], categories=lessons).codes.astype(np.int64)
    flat = (lesson_codes * n_t + data[s.TEACHER_LAST_MOVE].to_numpy()) * n_s + data[
        s.LABEL
    ].to_numpy()
    per_lesson = np.bincount(flat, minlength=len(lessons) * n_t * n_s).reshape(
        len(lessons), n_t, n_s
    )

    counts = per_lesson.sum(axis=0)
    probabilities = counts / counts.sum(axis=1, keepdims=True)
    marginal = counts.sum(axis=0) / counts.sum()
    lift = probabilities / marginal

    chi2, p_value, dof, _ = chi2_contingency(counts)
    weights = resample_weights(len(lessons), config.bootstrap.n_resamples, config.seed)
    samples = cramers_v(np.einsum("rl,lij->rij", weights, per_lesson))
    alpha = (1.0 - config.bootstrap.confidence) / 2.0
    low, high = np.quantile(samples, [alpha, 1.0 - alpha])

    def frame(values: np.ndarray) -> pd.DataFrame:
        table = pd.DataFrame(values, index=teacher_names, columns=student_names)
        table.index.name = "Öğretmenin son hamlesi"
        return table

    return TransitionResult(
        counts=frame(counts),
        probabilities=frame(probabilities),
        lift=frame(lift),
        chi2=float(chi2),
        dof=int(dof),
        p_value=float(p_value),
        cramers_v=Interval(float(cramers_v(counts)), float(low), float(high)),
        n_pairs=int(counts.sum()),
        n_lessons=len(lessons),
    )

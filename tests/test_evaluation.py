"""Ölçütlerin ve kümeli bootstrap'in doğruluğunu sınar."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import f1_score

from talkmoves.analysis.transitions import cramers_v
from talkmoves.evaluation import bootstrap
from talkmoves.evaluation.metrics import confusion, f1_from_confusion, summary_scores
from talkmoves.labels import STUDENT_IDS


@pytest.fixture()
def predictions():
    rng = np.random.default_rng(0)
    n = 600
    y_true = rng.integers(0, len(STUDENT_IDS), size=n)
    # Yaklaşık %60 doğru, gerisi rastgele.
    y_pred = np.where(rng.random(n) < 0.6, y_true, rng.integers(0, len(STUDENT_IDS), size=n))
    lessons = pd.Series([f"ders{i % 12:02d}" for i in range(n)])
    return lessons, pd.Series(y_true), pd.Series(y_pred)


def test_macro_f1_matches_sklearn(predictions):
    _, y_true, y_pred = predictions
    expected = f1_score(y_true, y_pred, labels=list(STUDENT_IDS), average="macro", zero_division=0)
    assert f1_from_confusion(confusion(y_true, y_pred)).mean() == pytest.approx(expected)
    assert summary_scores(y_true, y_pred)["macro_f1"] == pytest.approx(expected)


def test_unpredicted_class_scores_zero():
    y_true = pd.Series([0, 0, 1, 1])
    y_pred = pd.Series([0, 0, 0, 0])
    f1 = f1_from_confusion(confusion(y_true, y_pred))
    assert f1[1] == 0.0
    assert f1[0] == pytest.approx(2 / 3)


def test_lesson_confusions_sum_to_global_confusion(predictions):
    lessons, y_true, y_pred = predictions
    order = sorted(lessons.unique())
    per_lesson = bootstrap.lesson_confusions(lessons, y_true, y_pred, order)
    assert per_lesson.shape == (len(order), len(STUDENT_IDS), len(STUDENT_IDS))
    assert np.array_equal(per_lesson.sum(axis=0), confusion(y_true, y_pred))


def test_resample_weights_draw_whole_lessons():
    weights = bootstrap.resample_weights(n_lessons=12, n_resamples=50, seed=1)
    assert weights.shape == (50, 12)
    assert (weights.sum(axis=1) == 12).all()
    assert np.array_equal(weights, bootstrap.resample_weights(12, 50, seed=1))


def test_interval_contains_estimate_and_paired_difference_is_antisymmetric(predictions):
    lessons, y_true, y_pred = predictions
    order = sorted(lessons.unique())
    weights = bootstrap.resample_weights(len(order), 500, seed=3)
    good = bootstrap.lesson_confusions(lessons, y_true, y_pred, order)
    bad = bootstrap.lesson_confusions(lessons, y_true, pd.Series(np.zeros(len(y_true), int)), order)

    interval = bootstrap.macro_f1_interval(good, weights, 0.95)
    assert interval.low <= interval.estimate <= interval.high

    forward, p_forward = bootstrap.paired_difference(good, bad, weights, 0.95)
    backward, p_backward = bootstrap.paired_difference(bad, good, weights, 0.95)
    assert forward.estimate == pytest.approx(-backward.estimate)
    assert forward.low > 0  # iyi model anlamlı biçimde daha iyi
    assert p_forward == pytest.approx(p_backward)
    assert p_forward < 0.05

    same, p_same = bootstrap.paired_difference(good, good, weights, 0.95)
    assert same.estimate == 0.0 and p_same == 1.0


def test_cramers_v_bounds():
    independent = np.array([[10, 20], [20, 40]])
    perfect = np.array([[30, 0], [0, 30]])
    assert cramers_v(independent) == pytest.approx(0.0, abs=1e-12)
    assert cramers_v(perfect) == pytest.approx(1.0)
    # Toplu (vektörel) hesap tek tek hesapla aynı sonucu verir.
    stacked = cramers_v(np.stack([independent, perfect]))
    assert stacked == pytest.approx([0.0, 1.0], abs=1e-12)

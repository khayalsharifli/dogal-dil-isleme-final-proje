"""Model kurulumu ve doğrulama kümesinde hiperparametre seçimi."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline

from talkmoves.conditions import Condition
from talkmoves.config import Config
from talkmoves.data import schema as s
from talkmoves.features import build_features
from talkmoves.labels import STUDENT_IDS

logger = logging.getLogger(__name__)


@dataclass
class FittedCondition:
    """Bir koşulun eğitilmiş modeli ve seçim süreci."""

    condition: Condition
    model: BaseEstimator
    best_c: float | None
    validation_scores: dict[float, float]  # C -> doğrulama macro-F1


def build_model(condition: Condition, config: Config, c: float | None) -> BaseEstimator:
    """Koşula uygun tahminleyiciyi kurar.

    Girdi kullanmayan temel koşul en sık sınıfı tahmin eder; diğer bütün
    koşullar aynı sınıflandırıcıyı (çok sınıflı lojistik regresyon) kullanır.
    """
    if condition.is_majority_baseline:
        return DummyClassifier(strategy="most_frequent")
    classifier = LogisticRegression(
        C=c,
        class_weight=config.model.class_weight,
        max_iter=config.model.max_iter,
        random_state=config.seed,
    )
    return Pipeline(
        [("features", build_features(condition, config.model)), ("classifier", classifier)]
    )


def macro_f1(y_true, y_pred) -> float:
    """Bütün öğrenci sınıfları üzerinden macro-F1 (hiç tahmin edilmeyen sınıf 0 sayılır)."""
    return float(
        f1_score(y_true, y_pred, labels=list(STUDENT_IDS), average="macro", zero_division=0)
    )


def fit_condition(
    condition: Condition, train: pd.DataFrame, validation: pd.DataFrame, config: Config
) -> FittedCondition:
    """Koşulu eğitir; C değerini doğrulama macro-F1'ine göre seçer.

    Test kümesi bu işlevin hiçbir yerinde kullanılmaz.
    """
    if condition.is_majority_baseline:
        model = build_model(condition, config, None).fit(train, train[s.LABEL])
        score = macro_f1(validation[s.LABEL], model.predict(validation))
        return FittedCondition(condition, model, None, {float("nan"): score})

    scores: dict[float, float] = {}
    models: dict[float, BaseEstimator] = {}
    for c in config.model.c_grid:
        model = build_model(condition, config, c).fit(train, train[s.LABEL])
        scores[c] = macro_f1(validation[s.LABEL], model.predict(validation))
        models[c] = model
        logger.info("  %s  C=%-5g  doğrulama macro-F1=%.4f", condition.code, c, scores[c])

    # Eşitlikte daha küçük C (daha güçlü düzenlileştirme) tercih edilir.
    best_c = max(sorted(scores), key=lambda value: scores[value])
    return FittedCondition(condition, models[best_c], best_c, scores)

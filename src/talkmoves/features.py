"""Koşula göre özellik çıkarımı (scikit-learn `ColumnTransformer`).

Bütün dönüşümler bir `Pipeline` içinde yaşar: TF-IDF sözlüğü ve ağırlıkları
yalnızca `fit` edilen (eğitim) veriden öğrenilir, doğrulama ve test verisine
yalnızca uygulanır.
"""

from __future__ import annotations

from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer

from talkmoves.conditions import Condition
from talkmoves.config import ModelConfig
from talkmoves.data import schema as s
from talkmoves.labels import TEACHER_IDS

# Varsayılan desen tek karakterli belirteçleri atar; matematik dersinde "5" ya da
# "x" gibi yanıtlar anlam taşıdığı için tek karakterler de tutulur.
_TOKEN_PATTERN = r"(?u)\b\w+\b"

MOVE_COLUMNS: list[str] = [s.last_move_column(i) for i in TEACHER_IDS] + [
    s.run_move_column(i) for i in TEACHER_IDS
]


def _text_vectorizer(config: ModelConfig) -> TfidfVectorizer:
    """Kelime n-gram TF-IDF. Durak kelimeler atılmaz: "why", "because", "not"
    gibi işlev kelimeleri konuşma hamlesinin başlıca ipuçlarıdır."""
    return TfidfVectorizer(
        lowercase=True,
        token_pattern=_TOKEN_PATTERN,
        ngram_range=config.word_ngram_range,
        min_df=config.min_df,
        sublinear_tf=config.sublinear_tf,
    )


def build_features(condition: Condition, config: ModelConfig) -> ColumnTransformer:
    """Koşulun kullandığı girdi bileşenlerinden özellik dönüştürücüsünü kurar."""
    transformers = []
    if condition.student_text:
        transformers.append(("student_text", _text_vectorizer(config), s.STUDENT_TEXT))
    if condition.teacher_text:
        # Öğretmen ve öğrenci metni ayrı sözlüklerle temsil edilir: aynı kelime
        # (ör. "why") konuşana göre farklı anlam taşır.
        transformers.append(("teacher_text", _text_vectorizer(config), s.TEACHER_TEXT))
    if condition.teacher_move:
        transformers.append(("teacher_move", "passthrough", MOVE_COLUMNS))
    if not transformers:
        raise ValueError(f"{condition.code} koşulu özellik kullanmıyor.")
    return ColumnTransformer(transformers, remainder="drop", sparse_threshold=1.0)

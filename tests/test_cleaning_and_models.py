"""Temizleme kuralları, özellik çıkarımı ve model seçimi sınamaları."""

from __future__ import annotations

import pandas as pd
from conftest import make_utterances

from talkmoves.conditions import CONDITIONS, CONTRASTS, by_code
from talkmoves.data import schema as s
from talkmoves.data.cleaning import CleaningLog, clean_utterances, normalize_text
from talkmoves.data.pairs import build_pairs
from talkmoves.features import MOVE_COLUMNS, build_features
from talkmoves.models import fit_condition


def test_normalize_text_keeps_real_words_and_marks_missing():
    text, missing = normalize_text(
        pd.Series(["  two   thirds ", "nan", None, "None", ""]), "bosmetin"
    )
    assert list(text) == ["two thirds", "bosmetin", "bosmetin", "None", "bosmetin"]
    assert list(missing) == [False, True, True, False, True]


def test_clean_resolves_label_by_speaker_and_drops_duplicates(config):
    raw = pd.DataFrame(
        {
            s.LESSON: ["a", "a", "kopya"],
            s.ROW: [0, 1, 0],
            s.SPEAKER: ["T", "S", "T"],
            s.SENTENCE: ["why", "nan", "why"],
            s.TEACHER_MOVE: [6.0, 2.0, 6.0],  # ikinci satır çift etiketli
            s.STUDENT_MOVE: [None, 3.0, None],
            s.SOURCE_SPLIT: [s.TRAIN] * 3,
        }
    )
    log = CleaningLog()
    clean = clean_utterances(raw, {"kopya"}, config, log)
    assert list(clean[s.LESSON]) == ["a", "a"]
    assert clean.loc[1, s.STUDENT_MOVE] == 3 and pd.isna(clean.loc[1, s.TEACHER_MOVE])
    assert clean.loc[1, s.SENTENCE] == config.data.missing_text_token
    assert [step["Kalan kayıt"] for step in log.steps] == [3, 3, 3, 2]


def test_conditions_are_consistent():
    codes = [c.code for c in CONDITIONS]
    assert len(codes) == len(set(codes))
    # Görev A'da öğrenci metni hiçbir koşulda kullanılmaz; Görev B'de hep kullanılır.
    assert not any(c.student_text for c in CONDITIONS if c.task == "A")
    assert all(c.student_text for c in CONDITIONS if c.task == "B")
    # Her karşılaştırma tam olarak bir bileşeni değiştirir.
    for tested, reference in CONTRASTS:
        a, b = by_code(tested), by_code(reference)
        changed = sum(
            x != y
            for x, y in (
                (a.student_text, b.student_text),
                (a.teacher_text, b.teacher_text),
                (a.teacher_move, b.teacher_move),
            )
        )
        assert changed == 1 and a.task == b.task


def _toy_pairs(config) -> pd.DataFrame:
    """Öğrenci hamlesi yalnızca öğretmen hamlesinden çıkarılabilen yapay veri."""
    rows = []
    for lesson in range(12):
        for _ in range(6):
            rows += [(f"d{lesson}", "T", "tell me", 6), (f"d{lesson}", "S", "hmm", 4)]
            rows += [(f"d{lesson}", "T", "tell me", 5), (f"d{lesson}", "S", "hmm", 3)]
    pairs = build_pairs(make_utterances(rows), config, CleaningLog())
    lesson_number = pairs[s.LESSON].str[1:].astype(int)
    pairs[s.SPLIT] = lesson_number.map(lambda n: s.TRAIN if n < 8 else s.VALIDATION)
    return pairs


def test_feature_blocks_follow_the_condition(config):
    pairs = _toy_pairs(config)
    only_move = build_features(by_code("A1"), config.model).fit_transform(pairs)
    assert only_move.shape[1] == len(MOVE_COLUMNS)
    everything = build_features(by_code("B3"), config.model).fit_transform(pairs)
    assert everything.shape[1] > len(MOVE_COLUMNS)


def test_teacher_move_is_what_the_model_learns_from(config):
    pairs = _toy_pairs(config)
    train = pairs[pairs[s.SPLIT].eq(s.TRAIN)]
    validation = pairs[pairs[s.SPLIT].eq(s.VALIDATION)]

    with_move = fit_condition(by_code("A1"), train, validation, config)
    assert max(with_move.validation_scores.values()) > 0.39  # 5 sınıftan 2'si kusursuz: 2/5

    text_only = fit_condition(by_code("B0"), train, validation, config)
    assert max(text_only.validation_scores.values()) < max(with_move.validation_scores.values())

    majority = fit_condition(by_code("A0"), train, validation, config)
    assert majority.best_c is None

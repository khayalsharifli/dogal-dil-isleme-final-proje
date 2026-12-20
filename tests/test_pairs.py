"""Öğretmen-öğrenci çiftlerinin doğru kurulduğunu sınar."""

from __future__ import annotations

from conftest import make_utterances

from talkmoves.data import schema as s
from talkmoves.data.cleaning import CleaningLog
from talkmoves.data.pairs import build_pairs

ROWS = [
    ("ders1", "S", "ders başında öğrenci", 0),  # öncesinde öğretmen yok -> çıkarılır
    ("ders1", "T", "bir", 0),
    ("ders1", "T", "iki", 1),
    ("ders1", "T", "üç", 0),
    ("ders1", "T", "why is that", 6),
    ("ders1", "S", "because it is half", 4),
    ("ders1", "S", "and so on", 0),
    ("ders1", "T", "what is 4 times 50", 5),
    ("ders1", "S", "200", 3),
    ("ders2", "T", "okay", 0),
    ("ders2", "S", "yes", 0),
]


def _pairs(config):
    return build_pairs(make_utterances(ROWS), config, CleaningLog())


def test_student_sentences_without_preceding_teacher_are_dropped(config):
    pairs = _pairs(config)
    assert len(pairs) == 4
    assert "ders başında öğrenci" not in set(pairs[s.STUDENT_TEXT])


def test_teacher_context_uses_last_sentences_of_the_run(config):
    first = _pairs(config).iloc[0]
    expected = " ".join(["iki", "üç", "why is that"][-config.pairs.teacher_context_sentences :])
    assert first[s.TEACHER_TEXT] == expected
    assert first[s.TEACHER_RUN_LENGTH] == 4


def test_teacher_move_features(config):
    first = _pairs(config).iloc[0]
    assert first[s.TEACHER_LAST_MOVE] == 6
    assert first[s.last_move_column(6)] == 1
    assert first[s.last_move_column(1)] == 0
    # Sıra boyunca geçen bütün hamleler işaretlenir: 0, 1 ve 6.
    assert [first[s.run_move_column(i)] for i in range(7)] == [1, 1, 0, 0, 0, 0, 1]


def test_position_and_shared_context_within_student_run(config):
    pairs = _pairs(config)
    assert list(pairs[s.POSITION_IN_RUN]) == [1, 2, 1, 1]
    # Aynı öğrenci sırasındaki iki cümle aynı öğretmen bağlamını paylaşır.
    assert pairs.iloc[0][s.TEACHER_TEXT] == pairs.iloc[1][s.TEACHER_TEXT]


def test_context_never_crosses_lesson_boundary(config):
    last = _pairs(config).iloc[-1]
    assert last[s.LESSON] == "ders2"
    assert last[s.TEACHER_TEXT] == "okay"

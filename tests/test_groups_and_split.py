"""Ders grupları, kopya tespiti ve sızıntısız bölme sınamaları."""

from __future__ import annotations

import pandas as pd
import pytest

from talkmoves.data import schema as s
from talkmoves.data.groups import assign_groups, find_duplicates, lesson_overlaps, series_key
from talkmoves.data.split import assert_no_leakage, assign_splits


def test_series_key_groups_parts_and_teachers():
    assert series_key("Boats and Fish 1_Grade 4.xlsx") == series_key(
        "Boats and Fish 3_Grade 4.xlsx"
    )
    assert series_key("MOLLY MCNINCH pt 1.xlsx") == series_key("MOLLY MCNINCH pt 6.xlsx")
    assert series_key("TalkBack.Year1.Smith.Fall.103020.xlsx") == "talkback:smith"
    assert series_key("TalkBack.Year2.Smith.Spring.050421.xlsx") == "talkback:smith"
    assert series_key("TalkBack.Year1.Levy.Fall.121119.xlsx") != "talkback:smith"


def _utterances() -> pd.DataFrame:
    long_a = [f"this is a fairly long sentence number {i} about fractions" for i in range(10)]
    long_b = [
        f"completely different long sentence number {i} about geometry here" for i in range(10)
    ]
    rows = (
        [("orijinal.xlsx", text) for text in long_a]
        + [
            ("kopya.xlsx", text)
            for text in long_a[:9] + ["one more unique long sentence in the copy"]
        ]
        + [("baska.xlsx", text) for text in long_b]
    )
    return pd.DataFrame(rows, columns=[s.LESSON, s.SENTENCE])


def test_overlap_and_duplicate_detection(config):
    overlaps = lesson_overlaps(_utterances(), config)
    top = overlaps.iloc[0]
    assert {top["lesson_a"], top["lesson_b"]} == {"orijinal.xlsx", "kopya.xlsx"}
    assert top["overlap"] == pytest.approx(0.9)

    source = {"orijinal.xlsx": s.TRAIN, "kopya.xlsx": s.TRAIN, "baska.xlsx": s.TRAIN}
    assert find_duplicates(overlaps, source, threshold=0.8) == {"orijinal.xlsx"}
    # Test dersi asla çıkarılmaz; kopyası eğitimdeyse eğitimdeki çıkarılır.
    source["orijinal.xlsx"] = s.TEST
    assert find_duplicates(overlaps, source, threshold=0.8) == {"kopya.xlsx"}


def test_similar_lessons_share_a_group(config):
    overlaps = lesson_overlaps(_utterances(), config)
    groups = assign_groups(["orijinal.xlsx", "kopya.xlsx", "baska.xlsx"], overlaps, threshold=0.3)
    assert groups["orijinal.xlsx"] == groups["kopya.xlsx"]
    assert groups["baska.xlsx"] != groups["kopya.xlsx"]


def _pairs(n_groups: int = 20, lessons_per_group: int = 3, rows_per_lesson: int = 5) -> tuple:
    rows, groups = [], {}
    for g in range(n_groups):
        for k in range(lessons_per_group):
            lesson = f"g{g:02d}_ders{k}.xlsx"
            groups[lesson] = f"g{g:02d}"
            source = s.TEST if g >= n_groups - 2 else s.TRAIN
            rows += [(lesson, source)] * rows_per_lesson
    return pd.DataFrame(rows, columns=[s.LESSON, s.SOURCE_SPLIT]), groups


def test_split_keeps_groups_together_and_official_test_intact(config):
    pairs, groups = _pairs()
    split = assign_splits(pairs, groups, config)
    assert_no_leakage(split)
    assert set(split[s.SPLIT]) == {s.TRAIN, s.VALIDATION, s.TEST}
    # Resmî test dersleri aynen test kümesidir.
    assert split[s.SPLIT].eq(s.TEST).equals(split[s.SOURCE_SPLIT].eq(s.TEST))


def test_split_is_deterministic(config):
    pairs, groups = _pairs()
    first = assign_splits(pairs, groups, config)[s.SPLIT]
    second = assign_splits(pairs, groups, config)[s.SPLIT]
    assert first.equals(second)


def test_leakage_is_detected():
    leaked = pd.DataFrame({s.LESSON: ["a", "a"], s.GROUP: ["g", "g"], s.SPLIT: [s.TRAIN, s.TEST]})
    with pytest.raises(AssertionError):
        assert_no_leakage(leaked)

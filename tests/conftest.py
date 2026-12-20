"""Testlerin ortak yardımcıları: gerçek veriye ihtiyaç duymayan küçük bir derlem."""

from __future__ import annotations

import pandas as pd
import pytest

from talkmoves.config import Config, load_config
from talkmoves.data import schema as s


@pytest.fixture(scope="session")
def config() -> Config:
    return load_config("configs/default.yaml")


def make_utterances(
    rows: list[tuple[str, str, str, int]], source_split: str = s.TRAIN
) -> pd.DataFrame:
    """(ders, konuşmacı, cümle, hamle) satırlarından temiz bir cümle tablosu kurar."""
    frame = pd.DataFrame(rows, columns=[s.LESSON, s.SPEAKER, s.SENTENCE, "move"])
    is_teacher = frame[s.SPEAKER].eq(s.TEACHER)
    frame[s.TEACHER_MOVE] = frame["move"].where(is_teacher).astype("Int64")
    frame[s.STUDENT_MOVE] = frame["move"].where(~is_teacher).astype("Int64")
    frame[s.ROW] = frame.groupby(s.LESSON, sort=False).cumcount()
    frame[s.SOURCE_SPLIT] = source_split
    frame[s.TEXT_MISSING] = False
    return frame.drop(columns="move")

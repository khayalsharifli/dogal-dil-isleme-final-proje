"""İşlenmiş tabloların diske yazılması ve geri okunması.

CSV okurken pandas "None", "NA", "null" gibi metinleri varsayılan olarak eksik
değer sayar. Bir öğrencinin yanıtı tam olarak "None" olabileceği için metin
sütunlarında bu davranış kapatılır.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from talkmoves.config import Config
from talkmoves.data import schema as s

_UTTERANCES = "utterances.csv"
_PAIRS = "pairs.csv"
_OVERLAPS = "lesson_overlaps.csv"


def _path(config: Config, name: str) -> Path:
    return config.paths.processed_dir / name


def _require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(
            f"{path} bulunamadı. Önce `python -m talkmoves prepare` komutunu çalıştırın."
        )
    return path


def save_processed(
    utterances: pd.DataFrame, pairs: pd.DataFrame, overlaps: pd.DataFrame, config: Config
) -> None:
    config.paths.ensure()
    utterances.to_csv(_path(config, _UTTERANCES), index=False, encoding="utf-8")
    pairs.to_csv(_path(config, _PAIRS), index=False, encoding="utf-8")
    overlaps.to_csv(_path(config, _OVERLAPS), index=False, encoding="utf-8")


def load_utterances(config: Config) -> pd.DataFrame:
    return pd.read_csv(
        _require(_path(config, _UTTERANCES)),
        keep_default_na=False,
        na_values={s.TEACHER_MOVE: [""], s.STUDENT_MOVE: [""]},
        dtype={s.SENTENCE: str, s.LESSON: str, s.TEACHER_MOVE: "Int64", s.STUDENT_MOVE: "Int64"},
    )


def load_pairs(config: Config) -> pd.DataFrame:
    return pd.read_csv(
        _require(_path(config, _PAIRS)),
        keep_default_na=False,
        dtype={s.STUDENT_TEXT: str, s.TEACHER_TEXT: str, s.LESSON: str, s.GROUP: str},
    )

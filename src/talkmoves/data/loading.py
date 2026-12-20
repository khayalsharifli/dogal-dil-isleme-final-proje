"""Ham veri setini okur ve ortak şemaya çevirir.

Veri setinin yazarları 567 dersi ders bazında eğitim (504) ve test (63)
olarak bölüp iki Excel dosyasında yayımlamıştır. Bu çalışma o resmî bölmeyi
kullanır; böylece sonuçlar önceki çalışmalarla aynı test derslerine dayanır.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from talkmoves.config import Config
from talkmoves.data import schema as s

logger = logging.getLogger(__name__)

# Ham dosyadaki sütun adı -> ortak şemadaki ad
_RAW_COLUMNS = {
    "Transcript": s.LESSON,
    "Speaker": s.SPEAKER,
    "Sentence": s.SENTENCE,
    "Tag": s.TEACHER_MOVE,
    "StudentTag": s.STUDENT_MOVE,
}


def _read_split(path: Path, source_split: str) -> pd.DataFrame:
    """Tek bir resmî bölüm dosyasını okur; satır sırası ders içi sıradır."""
    if not path.exists():
        raise FileNotFoundError(
            f"Veri dosyası bulunamadı: {path}\n"
            "Veri setini `data/raw/TalkMoves-main/` altına yerleştirin (bkz. data/README.md)."
        )
    logger.info("Okunuyor: %s", path.name)
    # `keep_default_na=False`: pandas "None", "NA" gibi hücreleri eksik değer sayar;
    # oysa bir öğrencinin yanıtı tam olarak "None" olabilir. Boş hücreler yine NaN okunur.
    frame = pd.read_excel(
        path, usecols=list(_RAW_COLUMNS), dtype={"Sentence": "string"}, keep_default_na=False
    )
    for column in ("Tag", "StudentTag"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.rename(columns=_RAW_COLUMNS)
    frame[s.SOURCE_SPLIT] = source_split
    # Dosyada dersler ardışık bloklar hâlindedir; ders içi sırayı açıkça saklarız.
    frame[s.ROW] = frame.groupby(s.LESSON, sort=False).cumcount()
    return frame


def load_raw_utterances(config: Config) -> pd.DataFrame:
    """Resmî eğitim ve test dosyalarını tek bir cümle tablosunda birleştirir."""
    raw_dir = config.paths.raw_dir
    frames = [
        _read_split(raw_dir / config.data.train_file, s.TRAIN),
        _read_split(raw_dir / config.data.test_file, s.TEST),
    ]
    utterances = pd.concat(frames, ignore_index=True)
    columns = [
        s.LESSON,
        s.ROW,
        s.SPEAKER,
        s.SENTENCE,
        s.TEACHER_MOVE,
        s.STUDENT_MOVE,
        s.SOURCE_SPLIT,
    ]
    return utterances[columns]

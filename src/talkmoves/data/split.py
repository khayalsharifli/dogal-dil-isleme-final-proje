"""Eğitim / doğrulama / test bölmesi ve sızıntı denetimi.

* **Test:** veri setinin resmî 63 test dersi. Yalnızca son değerlendirmede kullanılır.
* **Doğrulama:** resmî eğitim derslerinden, ders *grubu* bazında ayrılır
  (aynı ders, aynı ders serisi ve aynı öğretmen bölünmez).
"""

from __future__ import annotations

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

from talkmoves.config import Config
from talkmoves.data import schema as s


def assign_splits(pairs: pd.DataFrame, groups: dict[str, str], config: Config) -> pd.DataFrame:
    """Her çifte `split` ve `group` sütunlarını ekler."""
    frame = pairs.copy()
    frame[s.GROUP] = frame[s.LESSON].map(groups)
    frame[s.SPLIT] = frame[s.SOURCE_SPLIT].where(frame[s.SOURCE_SPLIT].eq(s.TEST), s.TRAIN)

    train_mask = frame[s.SPLIT].eq(s.TRAIN)
    train_groups = frame.loc[train_mask, s.GROUP]
    splitter = GroupShuffleSplit(
        n_splits=1, test_size=config.split.validation_fraction, random_state=config.seed
    )
    _, validation_positions = next(splitter.split(train_groups, groups=train_groups))
    validation_index = train_groups.index[validation_positions]
    frame.loc[validation_index, s.SPLIT] = s.VALIDATION
    return frame


def split_summary(pairs: pd.DataFrame) -> pd.DataFrame:
    """Kümelerin örnek, ders ve grup sayıları (makaledeki bölme tablosu)."""
    names = {s.TRAIN: "Eğitim", s.VALIDATION: "Doğrulama", s.TEST: "Test"}
    rows = []
    for split, label in names.items():
        part = pairs[pairs[s.SPLIT].eq(split)]
        rows.append(
            {
                "Küme": label,
                "Örnek sayısı": len(part),
                "Ders sayısı": part[s.LESSON].nunique(),
                "Grup sayısı": part[s.GROUP].nunique(),
            }
        )
    return pd.DataFrame(rows)


def leakage_report(pairs: pd.DataFrame, overlaps: pd.DataFrame) -> pd.DataFrame:
    """Kümeler arası sızıntı denetimi.

    Üç şey ölçülür: ortak ders sayısı, ortak grup sayısı ve farklı kümelere
    düşen ders çiftleri arasındaki en yüksek içerik örtüşmesi.
    """
    lesson_split = pairs.drop_duplicates(s.LESSON).set_index(s.LESSON)[s.SPLIT]
    cross = overlaps[
        overlaps["lesson_a"].isin(lesson_split.index)
        & overlaps["lesson_b"].isin(lesson_split.index)
    ].copy()
    cross["split_a"] = cross["lesson_a"].map(lesson_split)
    cross["split_b"] = cross["lesson_b"].map(lesson_split)

    labels = {s.TRAIN: "Eğitim", s.VALIDATION: "Doğrulama", s.TEST: "Test"}
    rows = []
    for a, b in ((s.TRAIN, s.VALIDATION), (s.TRAIN, s.TEST), (s.VALIDATION, s.TEST)):
        part_a, part_b = pairs[pairs[s.SPLIT].eq(a)], pairs[pairs[s.SPLIT].eq(b)]
        between = cross[
            (cross["split_a"].eq(a) & cross["split_b"].eq(b))
            | (cross["split_a"].eq(b) & cross["split_b"].eq(a))
        ]
        rows.append(
            {
                "Küme çifti": f"{labels[a]} – {labels[b]}",
                "Ortak ders": len(set(part_a[s.LESSON]) & set(part_b[s.LESSON])),
                "Ortak grup": len(set(part_a[s.GROUP]) & set(part_b[s.GROUP])),
                "En yüksek içerik örtüşmesi": round(float(between["overlap"].max()), 3)
                if len(between)
                else 0.0,
            }
        )
    return pd.DataFrame(rows)


def assert_no_leakage(pairs: pd.DataFrame) -> None:
    """Bölmenin temel güvencesi: hiçbir ders veya grup iki kümede birden yer almaz."""
    for column in (s.LESSON, s.GROUP):
        owners = pairs.groupby(column)[s.SPLIT].nunique()
        leaked = owners[owners > 1]
        if len(leaked):
            raise AssertionError(f"Sızıntı: {len(leaked)} {column} birden fazla kümede yer alıyor.")

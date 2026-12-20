"""Keşifsel veri analizi tabloları (makalenin 3. bölümü)."""

from __future__ import annotations

import pandas as pd

from talkmoves.data import schema as s
from talkmoves.labels import STUDENT_MOVES, TEACHER_MOVES, Move

_SPLIT_LABEL = {s.TRAIN: "Eğitim", s.VALIDATION: "Doğrulama", s.TEST: "Test"}


def corpus_overview(utterances: pd.DataFrame) -> pd.DataFrame:
    """Resmî bölümlere göre ders ve cümle sayıları, cümle uzunlukları."""
    words = utterances[s.SENTENCE].str.split().str.len()
    frame = utterances.assign(words=words, is_teacher=utterances[s.SPEAKER].eq(s.TEACHER))
    rows = []
    for name, part in [
        ("Resmî eğitim", frame[frame[s.SOURCE_SPLIT].eq(s.TRAIN)]),
        ("Resmî test", frame[frame[s.SOURCE_SPLIT].eq(s.TEST)]),
        ("Toplam", frame),
    ]:
        per_lesson = part.groupby(s.LESSON).size()
        rows.append(
            {
                "Bölüm": name,
                "Ders": part[s.LESSON].nunique(),
                "Cümle": len(part),
                "Öğretmen cümlesi": int(part["is_teacher"].sum()),
                "Öğrenci cümlesi": int((~part["is_teacher"]).sum()),
                "Öğrenci payı": float((~part["is_teacher"]).mean()),
                "Ders başına cümle (ortanca)": float(per_lesson.median()),
                "Öğretmen cümle uzunluğu (ort. kelime)": float(
                    part.loc[part["is_teacher"], "words"].mean()
                ),
                "Öğrenci cümle uzunluğu (ort. kelime)": float(
                    part.loc[~part["is_teacher"], "words"].mean()
                ),
            }
        )
    return pd.DataFrame(rows)


def _distribution(values: pd.Series, by: pd.Series, moves: tuple[Move, ...]) -> pd.DataFrame:
    """Sınıf dağılımı: her bölüm için sayı ve pay."""
    table = pd.DataFrame({"Sınıf": [m.name_tr for m in moves]})
    for key in by.drop_duplicates():
        counts = values[by.eq(key)].value_counts().reindex([m.id for m in moves], fill_value=0)
        label = _SPLIT_LABEL.get(key, key)
        table[f"{label} (n)"] = counts.to_numpy()
        table[f"{label} (%)"] = (counts / counts.sum()).to_numpy()
    return table


def teacher_move_distribution(utterances: pd.DataFrame) -> pd.DataFrame:
    """Öğretmen cümlelerinde hamle dağılımı (resmî bölümlere göre)."""
    teacher = utterances[utterances[s.SPEAKER].eq(s.TEACHER)]
    by = teacher[s.SOURCE_SPLIT].map({s.TRAIN: "Resmî eğitim", s.TEST: "Resmî test"})
    return _distribution(teacher[s.TEACHER_MOVE].astype(int), by, TEACHER_MOVES)


def student_move_distribution(pairs: pd.DataFrame) -> pd.DataFrame:
    """Deney verisinde (çiftlerde) hedef sınıf dağılımı; kümelere göre."""
    ordered = pairs.assign(_order=pairs[s.SPLIT].map({s.TRAIN: 0, s.VALIDATION: 1, s.TEST: 2}))
    ordered = ordered.sort_values("_order", kind="stable")
    return _distribution(ordered[s.LABEL], ordered[s.SPLIT], STUDENT_MOVES)


def pair_statistics(pairs: pd.DataFrame) -> pd.DataFrame:
    """Çiftlerin yapısal özellikleri: uzunluklar ve sıra içi konum."""
    student_words = pairs[s.STUDENT_TEXT].str.split().str.len()
    teacher_words = pairs[s.TEACHER_TEXT].str.split().str.len()
    rows = [
        ("Öğrenci cümlesi uzunluğu (kelime)", student_words),
        ("Öğretmen bağlamı uzunluğu (kelime)", teacher_words),
        ("Öğretmen sırasındaki cümle sayısı", pairs[s.TEACHER_RUN_LENGTH]),
        ("Öğrenci cümlesinin sıra içi konumu", pairs[s.POSITION_IN_RUN]),
    ]
    table = pd.DataFrame(
        [
            {
                "Özellik": name,
                "Ortalama": float(values.mean()),
                "Ortanca": float(values.median()),
                "%90": float(values.quantile(0.9)),
                "En büyük": int(values.max()),
            }
            for name, values in rows
        ]
    )
    extras = pd.DataFrame(
        [
            {
                "Özellik": "Sıradaki ilk cümle olan öğrenci cümlelerinin payı",
                "Ortalama": float(pairs[s.POSITION_IN_RUN].eq(1).mean()),
            },
            {
                "Özellik": "Metni eksik (yer tutuculu) öğrenci cümlelerinin payı",
                "Ortalama": float(pairs[s.TEXT_MISSING].astype(bool).mean()),
            },
            {
                "Özellik": "Tekrarlanan öğrenci cümlesi metinlerinin payı",
                "Ortalama": float(pairs[s.STUDENT_TEXT].str.lower().duplicated(keep=False).mean()),
            },
        ]
    )
    return pd.concat([table, extras], ignore_index=True)

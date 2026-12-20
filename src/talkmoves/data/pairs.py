"""Öğretmen sırası -> öğrenci cümlesi çiftlerini kurar (analiz birimi).

Tanımlar:

* **Sıra (run):** aynı konuşmacının art arda söylediği cümleler. Veri setindeki
  `Turn` sütunu derslerin bir kısmında boş olduğu için sıralar konuşmacı
  değişiminden yeniden türetilir.
* **Çift:** bir öğrenci cümlesi + ondan hemen önceki öğretmen sırası.

Her çift için öğretmen tarafından üç bilgi çıkarılır: sıranın son cümlelerinin
metni, son cümlenin hamlesi ve sıra boyunca kullanılan hamlelerin kümesi.
"""

from __future__ import annotations

import pandas as pd

from talkmoves.config import Config
from talkmoves.data import schema as s
from talkmoves.data.cleaning import CleaningLog
from talkmoves.labels import TEACHER_IDS

_RUN = "_run"


def _add_runs(utterances: pd.DataFrame) -> pd.DataFrame:
    """Her cümleye, dersin içinde kaçıncı sıraya ait olduğunu ekler."""
    frame = utterances.sort_values([s.LESSON, s.ROW], kind="stable").reset_index(drop=True)
    new_lesson = frame[s.LESSON].ne(frame[s.LESSON].shift())
    new_speaker = frame[s.SPEAKER].ne(frame[s.SPEAKER].shift())
    starts = (new_lesson | new_speaker).astype(int)
    frame[_RUN] = starts.groupby(frame[s.LESSON], sort=False).cumsum()
    return frame


def _summarize_teacher_runs(teacher: pd.DataFrame, context_sentences: int) -> pd.DataFrame:
    """Öğretmen sıralarını (ders, sıra) başına tek satıra indirger."""
    grouped = teacher.groupby([s.LESSON, _RUN], sort=False)
    summary = grouped.agg(
        **{
            s.TEACHER_TEXT: (s.SENTENCE, lambda x: " ".join(x.iloc[-context_sentences:])),
            s.TEACHER_LAST_MOVE: (s.TEACHER_MOVE, "last"),
            s.TEACHER_RUN_LENGTH: (s.SENTENCE, "size"),
        }
    )
    # Sıra boyunca hangi hamlelerin geçtiğini çok-etiketli (multi-hot) olarak sakla.
    moves = teacher[s.TEACHER_MOVE].astype(int)
    for move_id in TEACHER_IDS:
        present = moves.eq(move_id).groupby([teacher[s.LESSON], teacher[_RUN]], sort=False).any()
        summary[s.run_move_column(move_id)] = present.astype(int)
        summary[s.last_move_column(move_id)] = summary[s.TEACHER_LAST_MOVE].eq(move_id).astype(int)
    return summary.reset_index()


def build_pairs(utterances: pd.DataFrame, config: Config, log: CleaningLog) -> pd.DataFrame:
    """Temizlenmiş cümle tablosundan öğretmen-öğrenci çiftlerini üretir."""
    frame = _add_runs(utterances)
    is_teacher = frame[s.SPEAKER].eq(s.TEACHER)

    teacher_runs = _summarize_teacher_runs(
        frame[is_teacher], config.pairs.teacher_context_sentences
    )

    students = frame[~is_teacher].copy()
    log.add("Analiz birimi: yalnızca öğrenci cümleleri", len(students), "öğrenci cümlesi")

    students[s.POSITION_IN_RUN] = students.groupby([s.LESSON, _RUN], sort=False).cumcount() + 1
    # Sıralar dönüşümlü olduğundan, öğrenci sırasından bir önceki sıra öğretmenindir.
    students["_teacher_run"] = students[_RUN] - 1
    pairs = students.merge(
        teacher_runs,
        how="inner",
        left_on=[s.LESSON, "_teacher_run"],
        right_on=[s.LESSON, _RUN],
        suffixes=("", "_teacher"),
        validate="many_to_one",
    )
    log.add(
        "Öncesinde öğretmen sırası bulunmayan (ders başındaki) öğrenci cümlelerinin çıkarılması",
        len(pairs),
        "öğrenci cümlesi",
    )

    pairs = pairs.rename(columns={s.SENTENCE: s.STUDENT_TEXT, s.STUDENT_MOVE: s.LABEL})
    pairs[s.LABEL] = pairs[s.LABEL].astype(int)
    pairs[s.TEACHER_LAST_MOVE] = pairs[s.TEACHER_LAST_MOVE].astype(int)
    pairs = pairs.sort_values([s.LESSON, s.ROW], kind="stable").reset_index(drop=True)
    pairs.insert(0, s.PAIR_ID, range(len(pairs)))

    move_columns = [s.last_move_column(i) for i in TEACHER_IDS] + [
        s.run_move_column(i) for i in TEACHER_IDS
    ]
    columns = [
        s.PAIR_ID,
        s.LESSON,
        s.ROW,
        s.SOURCE_SPLIT,
        s.STUDENT_TEXT,
        s.TEXT_MISSING,
        s.POSITION_IN_RUN,
        s.TEACHER_TEXT,
        s.TEACHER_LAST_MOVE,
        s.TEACHER_RUN_LENGTH,
        *move_columns,
        s.LABEL,
    ]
    return pairs[columns]

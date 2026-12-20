"""Veri çerçevelerinde kullanılan sütun adları (yazım hatasına karşı tek kaynak)."""

from __future__ import annotations

# --- Cümle (utterance) tablosu -------------------------------------------------
LESSON = "lesson"  # transkript dosyasının adı = ders kimliği
ROW = "row"  # dersin içindeki sıra numarası
SPEAKER = "speaker"  # "T" (öğretmen) veya "S" (öğrenci)
SENTENCE = "sentence"
TEACHER_MOVE = "teacher_move"
STUDENT_MOVE = "student_move"
SOURCE_SPLIT = "source_split"  # veri setinin resmî bölümü: "train" / "test"
TEXT_MISSING = "text_missing"

TEACHER = "T"
STUDENT = "S"

# --- Öğretmen-öğrenci çifti tablosu ----------------------------------------------
PAIR_ID = "pair_id"
SPLIT = "split"  # "train" / "validation" / "test"
GROUP = "group"  # sızıntıyı önlemek için birlikte tutulan ders grubu
STUDENT_TEXT = "student_text"
TEACHER_TEXT = "teacher_text"
TEACHER_LAST_MOVE = "teacher_last_move"
TEACHER_RUN_LENGTH = "teacher_run_length"
POSITION_IN_RUN = "position_in_run"  # öğrenci sırasındaki kaçıncı cümle (1 = ilk yanıt)
LABEL = "label"  # hedef: öğrencinin konuşma hamlesi

TRAIN = "train"
VALIDATION = "validation"
TEST = "test"


def last_move_column(move_id: int) -> str:
    """Öğretmenin son cümlesindeki hamle için ikili (one-hot) sütun adı."""
    return f"t_last_{move_id}"


def run_move_column(move_id: int) -> str:
    """Öğretmen sırasında hamlenin en az bir kez geçtiğini gösteren sütun adı."""
    return f"t_run_{move_id}"

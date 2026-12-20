"""Konuşma hamlesi (talk move) etiketlerinin tek doğruluk kaynağı.

Sayısal kimlikler veri setinin hazır dosyalarındaki (`train_data_504.xlsx`,
`test_data_63.xlsx`) kodlamadır. Ham transkriptlerdeki özgün numaralar
(ör. "8 - press for accuracy") yazarların temizleme adımında bu sıraya
indirgenmiştir; tanımlar için veri setindeki `Coding Manual.pdf` esas alınır.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Move:
    """Tek bir konuşma hamlesi sınıfı."""

    id: int
    code: str  # şekil ve tablolarda kullanılan kısa ad
    name_tr: str
    name_en: str  # veri setindeki özgün ad


TEACHER_MOVES: tuple[Move, ...] = (
    Move(0, "Yok", "Hamle yok", "None"),
    Move(1, "BiradaTut", "Herkesi bir arada tutma", "Keeping everyone together"),
    Move(
        2, "İlişkilendir", "Öğrencileri ilişkilendirmeye yönlendirme", "Getting students to relate"
    ),
    Move(3, "Yinele", "Yineleme", "Restating"),
    Move(4, "YenidenSes", "Yeniden seslendirme", "Revoicing"),
    Move(5, "Doğruluk", "Doğruluk için zorlama", "Press for accuracy"),
    Move(6, "Gerekçe", "Akıl yürütme için zorlama", "Press for reasoning"),
)

STUDENT_MOVES: tuple[Move, ...] = (
    Move(0, "Yok", "Hamle yok", "None"),
    Move(1, "İlişki", "Başka bir öğrenciyle ilişkilendirme", "Relating to another student"),
    Move(2, "Bilgiİste", "Daha fazla bilgi isteme", "Asking for more information"),
    Move(3, "İddia", "İddia öne sürme", "Making a claim"),
    Move(4, "Kanıt", "Kanıt / gerekçe sunma", "Providing evidence or reasoning"),
)

TEACHER_IDS: tuple[int, ...] = tuple(m.id for m in TEACHER_MOVES)
STUDENT_IDS: tuple[int, ...] = tuple(m.id for m in STUDENT_MOVES)


def codes(moves: tuple[Move, ...]) -> list[str]:
    """Hamlelerin kısa adlarını kimlik sırasıyla döndürür."""
    return [m.code for m in moves]


def names_tr(moves: tuple[Move, ...]) -> list[str]:
    """Hamlelerin Türkçe adlarını kimlik sırasıyla döndürür."""
    return [m.name_tr for m in moves]

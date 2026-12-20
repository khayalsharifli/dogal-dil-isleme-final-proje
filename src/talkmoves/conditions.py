"""Deney koşulları: hangi koşulda modele hangi bilgi verilir.

İki görev vardır ve ikisinde de hedef aynıdır (öğrencinin konuşma hamlesi):

* **Görev A – yanıt tahmini:** öğrencinin cümlesi modele *gösterilmez*; model
  yalnızca öğretmenin söylediğine bakarak öğrencinin nasıl yanıt vereceğini
  tahmin eder. "Öğretmenin hamlesi öğrencinin yanıtını ne kadar belirliyor?"
  sorusunu ölçer.
* **Görev B – öğrenci cümlesi sınıflandırma:** öğrencinin cümlesi verilir;
  öğretmen bağlamının buna ne kattığı ölçülür.

Koşullar arasında yalnızca girdi bileşenleri değişir; model ailesi, ön işleme,
veri bölmesi ve hiperparametre arama yöntemi sabittir.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Condition:
    """Tek bir deney koşulu."""

    code: str
    task: str  # "A" veya "B"
    name: str
    student_text: bool = False
    teacher_text: bool = False
    teacher_move: bool = False

    @property
    def is_majority_baseline(self) -> bool:
        """Hiç girdi kullanmayan koşul: en sık sınıfı tahmin eder."""
        return not (self.student_text or self.teacher_text or self.teacher_move)

    @property
    def inputs(self) -> str:
        """Koşulun girdilerinin okunabilir özeti (tablolar için)."""
        parts = [
            label
            for used, label in (
                (self.student_text, "öğrenci metni"),
                (self.teacher_text, "öğretmen metni"),
                (self.teacher_move, "öğretmen hamlesi"),
            )
            if used
        ]
        return " + ".join(parts) if parts else "yok (en sık sınıf)"


CONDITIONS: tuple[Condition, ...] = (
    Condition("A0", "A", "Temel: en sık sınıf"),
    Condition("A1", "A", "Öğretmen hamlesi", teacher_move=True),
    Condition("A2", "A", "Öğretmen metni", teacher_text=True),
    Condition("A3", "A", "Öğretmen metni + hamlesi", teacher_text=True, teacher_move=True),
    Condition("B0", "B", "Temel: öğrenci metni", student_text=True),
    Condition("B1", "B", "Öğrenci metni + öğretmen hamlesi", student_text=True, teacher_move=True),
    Condition("B2", "B", "Öğrenci metni + öğretmen metni", student_text=True, teacher_text=True),
    Condition(
        "B3",
        "B",
        "Öğrenci metni + öğretmen metni + hamlesi",
        student_text=True,
        teacher_text=True,
        teacher_move=True,
    ),
)

# Anlamlılık sınaması yapılan karşılaştırmalar: (sınanan koşul, karşılaştırıldığı koşul).
# Her çift tek bir bileşenin katkısını yalıtır.
CONTRASTS: tuple[tuple[str, str], ...] = (
    ("A1", "A0"),  # hamle bilgisi, hiçbir bilgi olmamasına göre
    ("A2", "A0"),  # öğretmen metni, hiçbir bilgi olmamasına göre
    ("A3", "A2"),  # metnin üstüne hamle etiketi
    ("B1", "B0"),  # öğrenci metninin üstüne hamle etiketi (ana hipotez)
    ("B2", "B0"),  # öğrenci metninin üstüne öğretmen metni
    ("B3", "B2"),  # iki metnin üstüne hamle etiketi
)

BASELINE_BY_TASK: dict[str, str] = {"A": "A0", "B": "B0"}


def by_code(code: str) -> Condition:
    """Koda göre koşulu döndürür."""
    for condition in CONDITIONS:
        if condition.code == code:
            return condition
    raise KeyError(f"Bilinmeyen koşul: {code}")

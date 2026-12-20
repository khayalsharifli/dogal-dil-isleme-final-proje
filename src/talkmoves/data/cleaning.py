"""Ham cümle tablosunu deney verisine dönüştüren temizleme adımları.

Her adım kaç kaydın kaldığını `CleaningLog` içine yazar; makaledeki
"Veri temizleme adımları" tablosu doğrudan bu kayıttan üretilir.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from talkmoves.config import Config
from talkmoves.data import schema as s

# Yazarların hazır dosyalarında boş metin, "nan" dizgesi olarak saklanmıştır.
_MISSING_ARTIFACTS = frozenset({"", "nan"})


@dataclass
class CleaningLog:
    """Temizleme adımlarının izlenebilir kaydı."""

    steps: list[dict[str, object]] = field(default_factory=list)

    def add(self, action: str, remaining: int, unit: str) -> None:
        self.steps.append(
            {
                "Adım": len(self.steps),
                "İşlem ve gerekçe": action,
                "Kalan kayıt": remaining,
                "Birim": unit,
            }
        )

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.steps)


def normalize_text(sentences: pd.Series, missing_token: str) -> tuple[pd.Series, pd.Series]:
    """Boşlukları sadeleştirir; boş kalan metinlere yer tutucu koyar.

    Veri setinin hazır dosyalarında noktalama zaten silinmiştir. Yalnızca
    sayıdan oluşan yanıtlar (ör. "200") yazarların temizliğinde boş hücreye
    dönmüştür (dosyada "nan" olarak görünür); bu cümleler etiketli ve anlamlı
    olduğu için silinmez, ortak bir yer tutucu ile temsil edilir.

    Returns:
        (temizlenmiş metin, metnin eksik olup olmadığını gösteren maske)
    """
    text = sentences.fillna("").astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    missing = text.isin(_MISSING_ARTIFACTS)
    return text.mask(missing, missing_token), missing


def clean_utterances(
    utterances: pd.DataFrame, duplicate_lessons: set[str], config: Config, log: CleaningLog
) -> pd.DataFrame:
    """Cümle tablosunu temizler.

    Args:
        utterances: `load_raw_utterances` çıktısı.
        duplicate_lessons: başka bir dersin kopyası olduğu saptanan ve
            çıkarılacak dersler (bkz. `talkmoves.data.groups`).
        config: proje ayarları.
        log: adımların yazılacağı kayıt.
    """
    frame = utterances.copy()
    log.add("Ham veri (resmî eğitim + test dosyaları)", len(frame), "cümle")

    # 1) Konuşmacı etiketi dışındaki etiketi sil: az sayıda satırda hem öğretmen
    #    hem öğrenci etiketi doludur; konuşmacı sütunu belirleyicidir.
    is_teacher = frame[s.SPEAKER].eq(s.TEACHER)
    both = frame[s.TEACHER_MOVE].notna() & frame[s.STUDENT_MOVE].notna()
    frame.loc[~is_teacher, s.TEACHER_MOVE] = pd.NA
    frame.loc[is_teacher, s.STUDENT_MOVE] = pd.NA
    own_label = frame[s.TEACHER_MOVE].where(is_teacher, frame[s.STUDENT_MOVE])
    frame = frame[own_label.notna()].copy()
    log.add(
        f"Etiketin konuşmacıya göre belirlenmesi: çift etiketli {int(both.sum())} satırda "
        f"konuşmacının etiketi tutuldu; kendi etiketi olmayan satırlar çıkarıldı",
        len(frame),
        "cümle",
    )

    # 2) Metin normalleştirme: satır silinmez, eksik metin yer tutucuya çevrilir.
    frame[s.SENTENCE], frame[s.TEXT_MISSING] = normalize_text(
        frame[s.SENTENCE], config.data.missing_text_token
    )
    log.add(
        f"Boşluk normalleştirme; metni boş {int(frame[s.TEXT_MISSING].sum())} cümleye "
        f"'{config.data.missing_text_token}' yer tutucusu (silinmedi)",
        len(frame),
        "cümle",
    )

    # 3) Aynı transkriptin farklı adla ikinci kez yer aldığı dersleri çıkar.
    frame = frame[~frame[s.LESSON].isin(duplicate_lessons)].copy()
    log.add(
        f"Başka bir dersin kopyası olan {len(duplicate_lessons)} dersin çıkarılması "
        f"(uzun cümlelerde örtüşme ≥ {config.data.duplicate_threshold:.0%})",
        len(frame),
        "cümle",
    )

    for column in (s.TEACHER_MOVE, s.STUDENT_MOVE):
        frame[column] = frame[column].astype("Int64")
    return frame.reset_index(drop=True)

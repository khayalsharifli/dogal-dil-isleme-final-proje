"""Dersler arası içerik örtüşmesi: kopya ders tespiti ve sızıntısız gruplama.

Neden gerekli? Veri setinde bazı transkriptler farklı dosya adlarıyla iki kez
yer alır, bazı dersler de parçalara bölünmüştür ("pt 1", "pt 2" ...). Böyle
dersler eğitim ve doğrulama kümelerine ayrı düşerse model aynı cümleleri hem
görür hem de onlarla sınanır. Bu modül:

1. Dersleri uzun cümleleri üzerinden karşılaştırır (`lesson_overlaps`).
2. Neredeyse aynı olan dersleri kopya olarak işaretler (`find_duplicates`).
3. Benzer veya aynı seriden dersleri tek bir grupta toplar (`assign_groups`).
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from itertools import combinations

import pandas as pd

from talkmoves.config import Config
from talkmoves.data import schema as s

_TALKBACK = re.compile(r"^TalkBack\.Year\d+\.([A-Za-z]+)\.")


def series_key(lesson: str) -> str:
    """Ders adından "seri" anahtarı çıkarır.

    Subset 2 (TalkBack) derslerinde anahtar öğretmendir; böylece aynı
    öğretmenin dersleri bölünmez. Diğer derslerde numara ve parça ekleri
    atılır: "Boats and Fish 3_Grade 4.xlsx" -> "boats and fish grade".
    """
    match = _TALKBACK.match(lesson)
    if match:
        return f"talkback:{match.group(1).lower()}"
    name = re.sub(r"\.xlsx$", "", lesson, flags=re.IGNORECASE).lower()
    name = re.sub(r"\bpt\s*\d+", " ", name)
    name = re.sub(r"[\d_\W]+", " ", name)
    return " ".join(name.split())


def _long_sentences(utterances: pd.DataFrame, min_words: int) -> dict[str, set[str]]:
    """Her dersin, karşılaştırmaya giren (uzun) benzersiz cümle kümesi."""
    text = utterances[s.SENTENCE].fillna("").astype(str).str.lower().str.split().str.join(" ")
    keep = text.str.count(" ") + 1 >= min_words
    frame = pd.DataFrame({s.LESSON: utterances.loc[keep, s.LESSON], "text": text[keep]})
    return {lesson: set(group["text"]) for lesson, group in frame.groupby(s.LESSON)}


def lesson_overlaps(utterances: pd.DataFrame, config: Config) -> pd.DataFrame:
    """Ders çiftleri için içerik örtüşme oranını hesaplar.

    Örtüşme = ortak uzun cümle sayısı / küçük dersin uzun cümle sayısı.
    Çok sayıda derste geçen kalıp cümleler ("okay so what do you think ...")
    sayılmaz; aksi hâlde ilgisiz dersler benzer görünür.
    """
    sentences = _long_sentences(utterances, config.data.min_words_for_overlap)
    lessons_by_sentence: dict[str, set[str]] = defaultdict(set)
    for lesson, texts in sentences.items():
        for text in texts:
            lessons_by_sentence[text].add(lesson)

    shared: Counter[tuple[str, str]] = Counter()
    for lessons in lessons_by_sentence.values():
        if 1 < len(lessons) <= config.data.max_lessons_per_sentence:
            shared.update(combinations(sorted(lessons), 2))

    rows = [
        {
            "lesson_a": a,
            "lesson_b": b,
            "shared": count,
            "overlap": count / min(len(sentences[a]), len(sentences[b])),
        }
        for (a, b), count in shared.items()
    ]
    columns = ["lesson_a", "lesson_b", "shared", "overlap"]
    # Eşit örtüşmelerde sıra ders adına göre belirlenir: çıktı çalıştırmadan çalıştırmaya değişmez.
    return pd.DataFrame(rows, columns=columns).sort_values(
        ["overlap", "lesson_a", "lesson_b"], ascending=[False, True, True], ignore_index=True
    )


def find_duplicates(
    overlaps: pd.DataFrame, source_split: dict[str, str], threshold: float
) -> set[str]:
    """Kopya dersleri seçer; her kopya çiftinden biri tutulur.

    Test dersleri hiçbir zaman çıkarılmaz (resmî test kümesi değişmez);
    bir eğitim dersi bir test dersinin kopyasıysa eğitimdeki çıkarılır.
    İkisi de eğitimdeyse alfabetik olarak sonraki çıkarılır (belirlenimci).
    """
    removed: set[str] = set()
    pairs = overlaps[overlaps["overlap"] >= threshold]
    for a, b in zip(pairs["lesson_a"], pairs["lesson_b"], strict=True):
        if a in removed or b in removed:
            continue
        a_test, b_test = source_split[a] == s.TEST, source_split[b] == s.TEST
        if a_test and b_test:
            continue
        removed.add(a if b_test else b)
    return removed


class _UnionFind:
    """Ders gruplarını birleştirmek için küçük bir ayrık küme yapısı."""

    def __init__(self, items: list[str]) -> None:
        self._parent = {item: item for item in items}

    def find(self, item: str) -> str:
        while self._parent[item] != item:
            self._parent[item] = self._parent[self._parent[item]]
            item = self._parent[item]
        return item

    def union(self, a: str, b: str) -> None:
        root_a, root_b = self.find(a), self.find(b)
        if root_a != root_b:
            # Alfabetik olarak küçük olan kök kalır: sonuç girdi sırasından bağımsızdır.
            low, high = sorted((root_a, root_b))
            self._parent[high] = low


def assign_groups(lessons: list[str], overlaps: pd.DataFrame, threshold: float) -> dict[str, str]:
    """Her derse bir grup kimliği atar.

    İki ders, aynı seri anahtarını paylaşıyorsa veya içerikleri eşiğin
    üzerinde örtüşüyorsa aynı gruptadır (geçişli kapanış).
    """
    union_find = _UnionFind(sorted(lessons))
    first_by_key: dict[str, str] = {}
    for lesson in sorted(lessons):
        key = series_key(lesson)
        if key in first_by_key:
            union_find.union(first_by_key[key], lesson)
        else:
            first_by_key[key] = lesson

    known = set(lessons)
    similar = overlaps[overlaps["overlap"] >= threshold]
    for a, b in zip(similar["lesson_a"], similar["lesson_b"], strict=True):
        if a in known and b in known:
            union_find.union(a, b)
    return {lesson: union_find.find(lesson) for lesson in lessons}

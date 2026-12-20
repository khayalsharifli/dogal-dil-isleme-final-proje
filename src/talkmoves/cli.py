"""Komut satırı arayüzü.

Örnek:
    python -m talkmoves all
    python -m talkmoves evaluate --config configs/default.yaml
"""

from __future__ import annotations

import argparse
import logging
from collections.abc import Callable

from talkmoves import pipeline
from talkmoves.config import Config, load_config

_STAGES: dict[str, tuple[Callable[[Config], None], str]] = {
    "prepare": (pipeline.prepare, "Ham veriyi temizler, çiftleri kurar, veriyi böler."),
    "eda": (pipeline.eda, "Keşifsel analiz tablolarını ve Şekil 1'i üretir."),
    "transitions": (
        pipeline.transitions,
        "Öğretmen -> öğrenci geçiş analizini ve Şekil 2'yi üretir.",
    ),
    "experiment": (pipeline.experiment, "Koşulları eğitir ve test tahminlerini kaydeder."),
    "evaluate": (pipeline.evaluate, "Sonuç tablolarını, hata analizini ve Şekil 3-4'ü üretir."),
    "all": (pipeline.run_all, "Bütün aşamaları sırayla çalıştırır."),
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="talkmoves",
        description="TalkMoves: öğretmen konuşma hamlesinin öğrenci yanıtıyla ilişkisi.",
    )
    parser.add_argument(
        "stage", choices=list(_STAGES), help="; ".join(f"{k}: {v[1]}" for k, v in _STAGES.items())
    )
    parser.add_argument("--config", default="configs/default.yaml", help="YAML ayar dosyası.")
    parser.add_argument("--quiet", action="store_true", help="Yalnızca uyarıları göster.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.WARNING if args.quiet else logging.INFO,
        format="%(asctime)s  %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
    )
    stage, _ = _STAGES[args.stage]
    stage(load_config(args.config))
    return 0

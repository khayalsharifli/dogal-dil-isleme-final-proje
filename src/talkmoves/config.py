"""YAML yapılandırmasının tip güvenli karşılığı.

Bütün modüller ayarları buradaki veri sınıflarından okur; böylece bir deneyi
yeniden üretmek için gereken her şey `configs/default.yaml` içinde durur.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class PathsConfig:
    root: Path
    raw_dir: Path
    processed_dir: Path
    results_dir: Path

    @property
    def tables_dir(self) -> Path:
        return self.results_dir / "tables"

    @property
    def figures_dir(self) -> Path:
        return self.results_dir / "figures"

    def ensure(self) -> None:
        """Çıktı klasörlerini (yoksa) oluşturur."""
        for directory in (self.processed_dir, self.tables_dir, self.figures_dir):
            directory.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class DataConfig:
    train_file: str
    test_file: str
    missing_text_token: str
    min_words_for_overlap: int
    max_lessons_per_sentence: int
    duplicate_threshold: float
    group_threshold: float


@dataclass(frozen=True)
class PairsConfig:
    teacher_context_sentences: int


@dataclass(frozen=True)
class SplitConfig:
    validation_fraction: float


@dataclass(frozen=True)
class ModelConfig:
    word_ngram_range: tuple[int, int]
    min_df: int
    sublinear_tf: bool
    c_grid: tuple[float, ...]
    class_weight: str | None
    max_iter: int


@dataclass(frozen=True)
class BootstrapConfig:
    n_resamples: int
    confidence: float


@dataclass(frozen=True)
class ErrorsConfig:
    examples_per_confusion: int
    top_confusions: int
    max_chars: int


@dataclass(frozen=True)
class Config:
    seed: int
    paths: PathsConfig
    data: DataConfig
    pairs: PairsConfig
    split: SplitConfig
    model: ModelConfig
    bootstrap: BootstrapConfig
    errors: ErrorsConfig


def _find_root(config_path: Path) -> Path:
    """`pyproject.toml` dosyasını içeren ilk üst klasörü depo kökü kabul eder."""
    for candidate in (config_path.parent, *config_path.parents):
        if (candidate / "pyproject.toml").exists():
            return candidate
    return Path.cwd()


def load_config(path: str | Path = "configs/default.yaml") -> Config:
    """YAML dosyasını okuyup doğrulanmış bir `Config` nesnesi döndürür."""
    config_path = Path(path).resolve()
    with config_path.open(encoding="utf-8") as handle:
        raw: dict[str, Any] = yaml.safe_load(handle)

    root = _find_root(config_path)
    paths = PathsConfig(
        root=root,
        raw_dir=root / raw["paths"]["raw_dir"],
        processed_dir=root / raw["paths"]["processed_dir"],
        results_dir=root / raw["paths"]["results_dir"],
    )
    model = dict(raw["model"])
    model["word_ngram_range"] = tuple(model["word_ngram_range"])
    model["c_grid"] = tuple(float(c) for c in model["c_grid"])

    config = Config(
        seed=int(raw["seed"]),
        paths=paths,
        data=DataConfig(**raw["data"]),
        pairs=PairsConfig(**raw["pairs"]),
        split=SplitConfig(**raw["split"]),
        model=ModelConfig(**model),
        bootstrap=BootstrapConfig(**raw["bootstrap"]),
        errors=ErrorsConfig(**raw["errors"]),
    )
    _validate(config)
    return config


def _validate(config: Config) -> None:
    """Sessizce yanlış sonuç üretebilecek ayarları erken yakalar."""
    if not 0.0 < config.split.validation_fraction < 0.5:
        raise ValueError("split.validation_fraction 0 ile 0,5 arasında olmalıdır.")
    if not config.data.group_threshold <= config.data.duplicate_threshold <= 1.0:
        raise ValueError("group_threshold <= duplicate_threshold <= 1 olmalıdır.")
    if config.pairs.teacher_context_sentences < 1:
        raise ValueError("pairs.teacher_context_sentences en az 1 olmalıdır.")
    if not config.model.c_grid:
        raise ValueError("model.c_grid boş olamaz.")

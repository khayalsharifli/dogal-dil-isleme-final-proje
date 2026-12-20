"""Tabloları CSV (makine için) ve Markdown (insan için) olarak yazar."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def _format(value: object, decimals: int) -> str:
    """Hücre biçimi: ondalıklar Türkçe yazıma uygun olarak virgülle ayrılır."""
    if isinstance(value, bool):
        return "evet" if value else "hayır"
    if isinstance(value, float):
        if pd.isna(value):
            return "–"
        if value.is_integer() and abs(value) >= 10:
            return f"{int(value)}"
        return f"{value:.{decimals}f}".replace(".", ",")
    if value is None or value is pd.NA:
        return "–"
    return str(value).replace("|", "\\|")


def to_markdown(table: pd.DataFrame, decimals: int = 3, index: bool = False) -> str:
    """Ek bağımlılık gerektirmeden GitHub uyumlu Markdown tablosu üretir."""
    frame = table.reset_index() if index else table
    header = "| " + " | ".join(str(c) for c in frame.columns) + " |"
    align = (
        "| "
        + " | ".join(
            "---:" if pd.api.types.is_numeric_dtype(frame[c]) else "---" for c in frame.columns
        )
        + " |"
    )
    body = [
        "| " + " | ".join(_format(v, decimals) for v in row) + " |"
        for row in frame.itertuples(index=False, name=None)
    ]
    return "\n".join([header, align, *body]) + "\n"


def save_table(
    table: pd.DataFrame, directory: Path, name: str, decimals: int = 3, index: bool = False
) -> None:
    """Tabloyu `<name>.csv` ve `<name>.md` olarak kaydeder."""
    directory.mkdir(parents=True, exist_ok=True)
    table.to_csv(directory / f"{name}.csv", index=index, encoding="utf-8")
    (directory / f"{name}.md").write_text(to_markdown(table, decimals, index), encoding="utf-8")

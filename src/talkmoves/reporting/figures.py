"""Makalede ve README'de kullanılan şekiller (durağan PNG)."""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # ekran gerektirmeyen arka uç

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import TwoSlopeNorm  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from talkmoves.reporting import style  # noqa: E402


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def _percent(value: float) -> str:
    return f"%{value * 100:.1f}".replace(".", ",")


def _decimal(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def _wrap(labels: list[str], width: int = 14) -> list[str]:
    """Uzun eksen etiketlerini satırlara böler (eğik yazı yerine)."""
    return [textwrap.fill(label, width) for label in labels]


def _share_bars(ax: plt.Axes, names: list[str], shares: np.ndarray, title: str) -> None:
    """Yatay çubuklarla pay dağılımı; değerler çubuğun ucuna yazılır."""
    positions = np.arange(len(names))[::-1]
    ax.barh(positions, shares, height=0.62, color=style.BLUE)
    for position, share in zip(positions, shares, strict=True):
        ax.text(share + 0.008, position, _percent(share), va="center", fontsize=9)
    ax.set_yticks(positions, names)
    ax.set_xlim(0, max(shares) * 1.18)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(title)


def class_distribution(
    teacher_names: list[str],
    teacher_shares: np.ndarray,
    student_names: list[str],
    student_shares: np.ndarray,
    path: Path,
) -> None:
    """Şekil 1: öğretmen ve öğrenci konuşma hamlelerinin dağılımı."""
    style.apply_style()
    fig, axes = plt.subplots(
        1, 2, figsize=(11, 3.9), gridspec_kw={"wspace": 0.95, "width_ratios": [1, 1]}
    )
    _share_bars(axes[0], teacher_names, teacher_shares, "Öğretmen cümleleri")
    _share_bars(axes[1], student_names, student_shares, "Öğrenci cümleleri (hedef sınıf)")
    _save(fig, path)


def _heatmap(
    ax: plt.Axes,
    values: np.ndarray,
    rows: list[str],
    columns: list[str],
    labels: np.ndarray,
    cmap,
    norm=None,
    vmax: float | None = None,
) -> None:
    """Hücre değerleri yazılı ısı haritası; hücreler arasında ince beyaz aralık."""
    image = ax.imshow(
        values, cmap=cmap, norm=norm, vmin=None if norm else 0, vmax=vmax, aspect="auto"
    )
    ax.set_xticks(np.arange(len(columns)), _wrap(columns), fontsize=9)
    ax.set_yticks(np.arange(len(rows)), rows)
    ax.set_xticks(np.arange(-0.5, len(columns)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(rows)), minor=True)
    ax.grid(which="minor", color=style.SURFACE, linewidth=2)
    ax.tick_params(which="both", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for (i, j), label in np.ndenumerate(labels):
        rgba = image.cmap(image.norm(values[i, j]))
        luminance = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
        color = "#ffffff" if luminance < 0.55 else style.TEXT_PRIMARY
        ax.text(j, i, label, ha="center", va="center", fontsize=9, color=color)


def transition_heatmaps(probabilities: pd.DataFrame, lift: pd.DataFrame, path: Path) -> None:
    """Şekil 2: öğretmen hamlesinden sonra öğrenci hamlesi (olasılık ve kaldıraç)."""
    style.apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw={"wspace": 0.08})
    rows, columns = list(probabilities.index), list(probabilities.columns)

    values = probabilities.to_numpy()
    labels = np.vectorize(lambda v: _decimal(v))(values)
    _heatmap(axes[0], values, rows, columns, labels, style.SEQUENTIAL, vmax=1.0)
    axes[0].set_title("P(öğrenci hamlesi | öğretmenin son hamlesi)")
    axes[0].set_ylabel("Öğretmenin son hamlesi")

    log_lift = np.log2(lift.to_numpy())
    bound = float(np.abs(log_lift).max())
    norm = TwoSlopeNorm(vmin=-bound, vcenter=0.0, vmax=bound)
    labels = np.vectorize(lambda v: _decimal(v) + "×")(lift.to_numpy())
    _heatmap(axes[1], log_lift, rows, columns, labels, style.DIVERGING, norm=norm)
    axes[1].set_yticklabels([])
    axes[1].set_title("Kaldıraç: beklenene göre kaç kat (1× = fark yok)")
    fig.text(
        0.5,
        -0.1,
        "Kırmızı: beklenenden sık   ·   Mavi: beklenenden seyrek   ·   Gri: beklenen düzeyde",
        ha="center",
        color=style.TEXT_SECONDARY,
        fontsize=9,
    )
    _save(fig, path)


def condition_comparison(results: pd.DataFrame, baselines: set[str], path: Path) -> None:
    """Şekil 3: koşulların test macro-F1 değerleri ve %95 güven aralıkları.

    Args:
        results: `Koşul`, `Girdi`, `Görev`, `macro_f1`, `low`, `high` sütunları.
        baselines: temel koşulların kodları (gri gösterilir).
    """
    style.apply_style()
    titles = {
        "A": "Görev A – yanıt tahmini (öğrencinin cümlesi modele gösterilmez)",
        "B": "Görev B – öğrenci cümlesinin sınıflandırılması",
    }
    tasks = [task for task in titles if task in set(results["Görev"])]
    sizes = [int((results["Görev"] == task).sum()) for task in tasks]
    fig, axes = plt.subplots(
        len(tasks),
        1,
        figsize=(9, 1.1 + 0.62 * sum(sizes)),
        sharex=True,
        gridspec_kw={"height_ratios": sizes, "hspace": 0.38},
        squeeze=False,
    )
    upper = min(1.0, float(results["high"].max()) + 0.1)
    for ax, task in zip(axes[:, 0], tasks, strict=True):
        rows = results[results["Görev"] == task].iloc[::-1].reset_index(drop=True)
        for position, row in rows.iterrows():
            color = style.NEUTRAL if row["Koşul"] in baselines else style.BLUE
            ax.plot(
                [row["low"], row["high"]],
                [position, position],
                color=color,
                linewidth=2,
                solid_capstyle="round",
            )
            ax.plot(row["macro_f1"], position, "o", color=color, markersize=8)
            ax.text(
                row["high"] + 0.012, position, _decimal(row["macro_f1"], 3), va="center", fontsize=9
            )
        ax.set_yticks(range(len(rows)), [f"{r['Koşul']}  {r['Girdi']}" for _, r in rows.iterrows()])
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_xlim(0, upper)
        ax.set_title(titles[task])
        ax.xaxis.grid(True)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: _decimal(value, 1)))
    axes[-1, 0].set_xlabel(
        "Test macro-F1  (çizgi: ders bazında bootstrap %95 güven aralığı; gri: temel koşul)"
    )
    _save(fig, path)


def confusion_matrices(matrices: dict[str, np.ndarray], class_names: list[str], path: Path) -> None:
    """Şekil 4: satırda normalleştirilmiş karışıklık matrisleri (satır = gerçek sınıf)."""
    style.apply_style()
    fig, axes = plt.subplots(
        1,
        len(matrices),
        figsize=(6.2 * len(matrices), 4.6),
        gridspec_kw={"wspace": 0.08},
        squeeze=False,
    )
    for index, (ax, (title, matrix)) in enumerate(zip(axes[0], matrices.items(), strict=True)):
        shares = matrix / matrix.sum(axis=1, keepdims=True)
        labels = np.vectorize(lambda v: _decimal(v))(shares)
        _heatmap(ax, shares, class_names, class_names, labels, style.SEQUENTIAL, vmax=1.0)
        ax.set_title(title)
        ax.set_xlabel("Tahmin")
        if index == 0:
            ax.set_ylabel("Gerçek etiket")
        else:
            ax.set_yticklabels([])
    _save(fig, path)

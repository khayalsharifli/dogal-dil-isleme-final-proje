"""Şekillerin ortak görsel dili (renkler, yazı, eksenler).

Renk kuralları:

* Büyüklük (ısı haritası, pay) tek tonda açıktan koyuya gider.
* Beklenenin üstü / altı (kaldıraç) iki kutuplu ölçekle ve nötr gri orta
  noktayla gösterilir.
* Metin her zaman metin renginde kalır; seri rengi yalnızca işaretlerde kullanılır.
"""

from __future__ import annotations

import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e3e3e3"

BLUE = "#257de0"  # vurgulanan seri
BLUE_DARK = "#0e3d7e"
NEUTRAL = "#9c9c9c"  # bağlam / temel koşul

SEQUENTIAL = LinearSegmentedColormap.from_list(
    "tm_sequential", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
)
DIVERGING = LinearSegmentedColormap.from_list(
    "tm_diverging", ["#1757ac", "#84b9f3", "#efefef", "#f29a9a", "#c42f30"]
)


def apply_style() -> None:
    """Bütün şekiller için matplotlib varsayılanlarını ayarlar."""
    mpl.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "savefig.dpi": 200,
            "savefig.bbox": "tight",
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "text.color": TEXT_PRIMARY,
            "axes.labelcolor": TEXT_SECONDARY,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.edgecolor": GRID,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "xtick.color": TEXT_SECONDARY,
            "ytick.color": TEXT_SECONDARY,
            "xtick.labelcolor": TEXT_PRIMARY,
            "ytick.labelcolor": TEXT_PRIMARY,
            "grid.color": GRID,
            "grid.linewidth": 0.8,
        }
    )

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.animation import FFMpegWriter, FuncAnimation
from scipy.interpolate import PchipInterpolator

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import style  # noqa: E402

import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--format", choices=["short", "long"], default="short")
ap.add_argument("--final", action="store_true", help="full quality (default: draft)")
args = ap.parse_args()
FORMAT, DRAFT = args.format, not args.final

FPS, DPI = (15, 50) if DRAFT else (30, 100)
SECONDS, HOLD = (22, 3) if FORMAT == "short" else (24, 3)
COUNTRIES = ["CHN", "USA", "JPN", "IND", "KOR"]
short = FORMAT == "short"

style.apply_style()
df = pd.read_csv(ROOT / "data" / "clean" / "world_indicators.csv")
p = df[df.iso3.isin(COUNTRIES)].pivot(index="year", columns="iso3", values="gdp_pc_const").dropna()

t = np.linspace(p.index.min(), p.index.max(), 30 * (len(p) - 1) + 1)
v = {c: np.exp(PchipInterpolator(p.index, np.log(p[c]))(t)) for c in COUNTRIES}
n_anim = FPS * SECONDS
idx = np.r_[np.linspace(0, len(t) - 1, n_anim).astype(int), [len(t) - 1] * FPS * HOLD]

fig, ax = plt.subplots(figsize=style.SIZES[FORMAT], dpi=DPI)
ax.set(yscale="log", xlim=(t[0], t[-1] + (30 if short else 14)),
       ylim=(p.min().min() * 0.8, p.max().max() * 1.4),
       ylabel="Constant 2015 US$ (log scale)")
ax.set_title("Who got rich?\nGDP per capita since 1960" if short else "GDP per capita since 1960",
             loc="left", fontsize=44 if short else 30)
if short:
    fig.subplots_adjust(top=0.82, bottom=0.12, left=0.14, right=0.97)
fig.text(0.01, 0.01, "Source: World Bank (NY.GDP.PCAP.KD)", alpha=0.7)
year = ax.text(0.97, 0.08, "", transform=ax.transAxes, ha="right",
               fontsize=90 if short else 70, alpha=0.25, weight="bold")
art = {c: (ax.plot([], [], lw=4, color=style.COLORS[c])[0],
           ax.plot([], [], "o", ms=12, color=style.COLORS[c])[0],
           ax.text(0, 0, "", color=style.COLORS[c], fontsize=14 if short else 18,
                   weight="bold", va="center"))
       for c in COUNTRIES}


def update(f):
    i = idx[f]
    year.set_text(str(int(t[i])))
    last = 0
    for c in sorted(COUNTRIES, key=lambda c: v[c][i]):
        line, dot, label = art[c]
        y = v[c][i]
        line.set_data(t[: i + 1], v[c][: i + 1])
        dot.set_data([t[i]], [y])
        last = max(y, last * 1.12)
        label.set_position((t[i] + 0.8, last))
        label.set_text(f"{style.NAMES[c]}  ${y:,.0f}")


out = ROOT / "output" / f"video01_gdp_{FORMAT}_{'draft' if DRAFT else 'final'}.mp4"
out.parent.mkdir(exist_ok=True)
writer = FFMpegWriter(fps=FPS, codec="libx264", extra_args=["-preset", "ultrafast", "-pix_fmt", "yuv420p"])
FuncAnimation(fig, update, frames=len(idx)).save(
    out, writer=writer, dpi=DPI, progress_callback=lambda i, n: print(f"\r{i+1}/{n}", end=""))
print("\nsaved", out)
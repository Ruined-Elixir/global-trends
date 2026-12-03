import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.animation import FFMpegWriter, FuncAnimation

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import style  # noqa: E402

FORMAT = "long"            # "long" (16:9) or "short" (9:16)
FPS = 30
SECONDS = 20
FRAMES = FPS * SECONDS
COUNTRIES = ["CHN", "USA", "JPN", "IND", "KOR"]

style.apply_style()
df = pd.read_csv(ROOT / "data" / "clean" / "world_indicators.csv")
df = df[df["iso3"].isin(COUNTRIES)]
pivot = df.pivot(index="year", columns="iso3", values="gdp_pc_const")
pivot = pivot.interpolate(limit_area="inside")
years = pivot.index.to_numpy()

fig, ax = plt.subplots(figsize=style.SIZES[FORMAT], dpi=100)
ax.set_yscale("log")
ax.set_xlim(years.min(), years.max() + 6)
ax.set_ylim(pivot.min().min() * 0.8, pivot.max().max() * 1.3)
ax.set_title("GDP per capita since 1960 (constant 2015 US$, log scale)", loc="left")
fig.text(0.01, 0.01, "Source: World Bank (NY.GDP.PCAP.KD)", fontsize=14, alpha=0.7)

lines, labels = {}, {}
for c in COUNTRIES:
    (lines[c],) = ax.plot([], [], lw=4, color=style.COLORS[c])
    labels[c] = ax.text(0, 0, "", color=style.COLORS[c], fontsize=20,
                        fontweight="bold", va="center")


def update(frame):
    idx = max(1, int(frame / (FRAMES - 1) * (len(years) - 1)) + 1)
    for c in COUNTRIES:
        s = pivot[c].iloc[:idx].dropna()
        lines[c].set_data(s.index, s.values)
        if len(s):
            labels[c].set_position((s.index[-1] + 0.6, s.values[-1]))
            labels[c].set_text(style.NAMES[c])
    return list(lines.values()) + list(labels.values())


anim = FuncAnimation(fig, update, frames=FRAMES, blit=False)
out = ROOT / "output" / f"video01_gdp_{FORMAT}.mp4"
out.parent.mkdir(exist_ok=True)
anim.save(out, writer=FFMpegWriter(fps=FPS, bitrate=8000), dpi=100)
print("saved", out)
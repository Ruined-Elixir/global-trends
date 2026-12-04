import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.animation import FFMpegWriter, FuncAnimation  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

import style  # noqa: E402
from indicators import INDICATORS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FALLBACK = ["#bcbd22", "#7f7f7f", "#aec7e8", "#ffbb78", "#98df8a"]


def color(c):
    return style.COLORS.get(c) or FALLBACK[sum(map(ord, c)) % len(FALLBACK)]


def name(c):
    return style.NAMES.get(c, c)


def series(scene):
    ind = INDICATORS[scene["indicator"]]
    cs = scene["countries"]
    df = pd.read_csv(ROOT / "data" / "clean" / "world_indicators.csv")
    p = df[df.iso3.isin(cs)].pivot(index="year", columns="iso3",
                                   values=scene["indicator"])
    missing = [c for c in cs if c not in p.columns]
    if missing:
        sys.exit(f"No data for {missing} ({scene['indicator']})")
    p = p[cs].dropna().loc[scene.get("start", 1960):scene.get("end", 2024)]
    if len(p) < 2:
        sys.exit(f"Not enough overlapping years for {cs}")
    return p / ind["div"]


def render(scene, fmt, seconds, hold, draft, out):
    ind = INDICATORS[scene["indicator"]]
    p = series(scene)
    cs = list(p.columns)
    short = fmt == "short"
    log = scene.get("scale", ind["scale"]) == "log"
    fps, dpi = (15, 50) if draft else (30, 100)
    style.apply_style()

    t = np.linspace(p.index.min(), p.index.max(), 30 * (len(p) - 1) + 1)
    v = {}
    for c in cs:
        y = np.log(p[c]) if log else p[c]
        f = PchipInterpolator(p.index, y)(t)
        v[c] = np.exp(f) if log else f
    n_anim = fps * seconds
    idx = np.r_[np.linspace(0, len(t) - 1, n_anim).astype(int),
                [len(t) - 1] * fps * hold]

    lo, hi = p.min().min(), p.max().max()
    ylim = (lo * 0.8, hi * 1.4) if log else (min(0, lo * 1.1), hi * 1.15)
    gap = (ylim[1] - ylim[0]) * 0.045
    span = t[-1] - t[0]

    fig, ax = plt.subplots(figsize=style.SIZES[fmt], dpi=dpi)
    ax.set(yscale="log" if log else "linear",
           xlim=(t[0], t[-1] + span * (0.45 if short else 0.2)), ylim=ylim,
           ylabel=ind["label"] + (" - log scale" if log else ""))
    sub = scene.get("subtitle", f"{int(p.index.min())}-{int(p.index.max())}")
    ax.set_title(f"{scene['title']}\n{sub}", loc="left",
                 fontsize=44 if short else 30)
    if short:
        fig.subplots_adjust(top=0.82, bottom=0.12, left=0.14, right=0.97)
    note = scene.get("note", "")
    fig.text(0.01, 0.01, f"Source: World Bank WDI ({ind['code']}). {note}".strip(),
             alpha=0.7)
    year = ax.text(0.97, 0.08, "", transform=ax.transAxes, ha="right",
                   fontsize=90 if short else 70, alpha=0.25, weight="bold")
    art = {c: (ax.plot([], [], lw=4, color=color(c))[0],
               ax.plot([], [], "o", ms=12, color=color(c))[0],
               ax.text(0, 0, "", color=color(c), fontsize=14 if short else 18,
                       weight="bold", va="center")) for c in cs}

    def fmt_val(y):
        return f"{ind['prefix']}{y:,.{ind['decimals']}f}"

    def update(f):
        i = idx[f]
        year.set_text(str(int(t[i])))
        last = 0 if log else -np.inf
        for c in sorted(cs, key=lambda c: v[c][i]):
            line, dot, label = art[c]
            y = v[c][i]
            line.set_data(t[: i + 1], v[c][: i + 1])
            dot.set_data([t[i]], [y])
            last = max(y, last * 1.12) if log else max(y, last + gap)
            label.set_position((t[i] + span * 0.012, last))
            label.set_text(f"{name(c)}  {fmt_val(y)}")

    out.parent.mkdir(parents=True, exist_ok=True)
    writer = FFMpegWriter(fps=fps, codec="libx264",
                          extra_args=["-preset", "ultrafast", "-pix_fmt", "yuv420p"])
    FuncAnimation(fig, update, frames=len(idx)).save(
        out, writer=writer, dpi=dpi,
        progress_callback=lambda i, n: print(f"\r  render {i+1}/{n}", end=""))
    print()
    plt.close(fig)
    return out
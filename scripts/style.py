import matplotlib.pyplot as plt

COLORS = {
    "CHN": "#d62728", "USA": "#1f77b4", "JPN": "#e377c2",
    "IND": "#ff7f0e", "DEU": "#2ca02c", "CAN": "#8c564b",
    "KOR": "#9467bd", "GBR": "#17becf", "ITA": "#bcbd22",
    "FRA": "#1f77b4",
}
NAMES = {
    "CHN": "China", "USA": "United States", "JPN": "Japan",
    "IND": "India", "DEU": "Germany", "CAN": "Canada",
    "KOR": "South Korea", "GBR": "United Kingdom", "ITA": "Italy",
    "FRA": "France",
}
BG = "#0f1115"
FG = "#f2f2f2"
GRID = "#2a2e37"

SIZES = {"long": (19.2, 10.8), "short": (10.8, 19.2)}  # inches at dpi=100


def apply_style():
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG,
        "axes.edgecolor": GRID, "axes.labelcolor": FG,
        "xtick.color": FG, "ytick.color": FG, "text.color": FG,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "font.size": 20, "axes.titlesize": 30, "axes.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False,
    })
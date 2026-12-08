"""RetailPulse · presentation-grade charts (matplotlib + seaborn).
Run from the backend folder, venv active, uvicorn running:  python make_charts.py
Writes PNGs to backend/static/charts and frontend/public/charts.
"""
import json
import sys
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import seaborn as sns

API = "http://localhost:8000/api"
HERE = Path(__file__).resolve().parent
OUTS = [HERE / "static" / "charts", HERE.parent / "frontend" / "public" / "charts"]

PAPER, SURFACE = "#F4EFE2", "#FFFFFF"
INK, MUTED, LINE = "#232A35", "#5F6B7A", "#DFE5EC"
VIOLET, TEAL, AMBER = "#6D4FC2", "#0E7490", "#D97706"
ROSE, GREEN, BLUE = "#E11D48", "#15803D", "#2563EB"
HUES = [VIOLET, TEAL, AMBER, ROSE, GREEN, BLUE]
STATUS_COLORS = {
    "STOCKOUT_RISK": ROSE, "HIGH": "#DC2626", "OVERSTOCK_RISK": AMBER,
    "DECLINING": BLUE, "INCREASING": AMBER, "NORMAL": GREEN, "HEALTHY": GREEN,
}

sns.set_theme(style="whitegrid", rc={
    "figure.facecolor": PAPER, "axes.facecolor": SURFACE, "axes.edgecolor": LINE,
    "axes.labelcolor": MUTED, "text.color": INK, "xtick.color": MUTED,
    "ytick.color": MUTED, "grid.color": "#E7EBF0", "axes.titleweight": "bold",
    "axes.titlesize": 13, "axes.titlecolor": INK, "font.family": "DejaVu Sans",
    "axes.spines.top": False, "axes.spines.right": False,
})


def get(path, **params):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    with urllib.request.urlopen(url, timeout=240) as r:
        return json.load(r)


def new_fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=160)
    fig.patch.set_facecolor(PAPER)
    return fig, ax


def save(fig, name):
    for out in OUTS:
        out.mkdir(parents=True, exist_ok=True)
        fig.savefig(out / name, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    print("  saved", name)


def draw_trend(ax, dash):
    t = (dash.get("sales_trend") or [])[-90:]
    d = [datetime.fromisoformat(x["date"]) for x in t]
    u = np.array([x["units"] for x in t], dtype=float)
    ax.fill_between(d, u, color=TEAL, alpha=.16)
    ax.plot(d, u, color=TEAL, lw=1.6, label="Daily units")
    if len(u) >= 7:
        roll = np.convolve(u, np.ones(7) / 7, mode="valid")
        ax.plot(d[6:], roll, color=VIOLET, lw=2.6, label="7-day average")
    ax.set_title("Daily demand · last 90 days")
    ax.legend(frameon=False, loc="upper left")
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(ax.xaxis.get_major_locator()))


def draw_products(ax, dash):
    p = sorted(dash.get("top_products") or dash.get("products") or [],
               key=lambda x: x["revenue"], reverse=True)[:8]
    names = [x["product_name"] for x in p][::-1]
    rev = [x["revenue"] / 100000 for x in p][::-1]
    bars = ax.barh(names, rev, color=[HUES[i % 6] for i in range(len(names))][::-1], height=.62)
    ax.bar_label(bars, fmt="₹%.1fL", padding=6, color=INK, fontweight="bold", fontsize=9)
    ax.set_title("Top products by revenue")
    ax.set_xlabel("revenue (₹ lakh)")
    ax.set_xlim(0, max(rev) * 1.22)


def draw_forecast(ax, f):
    hd = [datetime.fromisoformat(x["date"]) for x in f["historical"]]
    hu = [x["units_sold"] for x in f["historical"]]
    fd = [datetime.fromisoformat(x) for x in f["future_dates"]]
    ax.plot(hd, hu, color=TEAL, lw=1.8, label="Historical")
    ax.plot(fd, f["best_forecast"], color=VIOLET, lw=2.6, ls="--", label=f"Forecast · {f['best_model']}")
    ax.axvline(hd[-1], color=AMBER, ls=":", lw=1.6)
    ax.axvspan(hd[-1], fd[-1], color=VIOLET, alpha=.06)
    ax.text(hd[-1], ax.get_ylim()[1], " NOW", color=AMBER, fontsize=9, fontweight="bold", va="top")
    ax.set_title(f"{f.get('category', 'Serums')} · history → prediction")
    ax.legend(frameon=False, loc="upper left")
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(ax.xaxis.get_major_locator()))


def draw_models(ax, f):
    items = [(k, v["MAPE"]) for k, v in f["model_metrics"].items() if v]
    names = [k for k, _ in items]
    vals = [v for _, v in items]
    colors = [VIOLET if n == f["best_model"] else "#C7CFDA" for n in names]
    sns.barplot(x=names, y=vals, hue=names, palette=colors, legend=False, ax=ax, width=.55)
    for i, v in enumerate(vals):
        ax.text(i, v + .4, f"{v}%", ha="center", fontweight="bold", color=INK, fontsize=10)
    ax.set_title("Model error · hidden test window (MAPE)")
    ax.set_ylabel("MAPE %")
    ax.set_ylim(0, max(vals) * 1.25)


def draw_risk(ax, alerts):
    a = alerts.get("alerts") or []
    sns.scatterplot(
        x=[x["forecast_avg"] for x in a], y=[x["change_pct"] for x in a],
        hue=[x["status"] for x in a], palette=STATUS_COLORS,
        s=85, edgecolor="white", linewidth=.9, ax=ax)
    ax.axhline(0, color=LINE, lw=1.2)
    ax.set_title("Inventory risk map")
    ax.set_xlabel("forecast demand (units/day)")
    ax.set_ylabel("change vs baseline (%)")
    leg = ax.legend(title="", frameon=True, fontsize=8, loc="upper left")
    leg.get_frame().set_facecolor(SURFACE)
    leg.get_frame().set_edgecolor(LINE)


def draw_monthly(ax, dash):
    groups = {}
    for x in dash.get("sales_trend") or []:
        groups[x["date"][:7]] = groups.get(x["date"][:7], 0) + x["units"]
    keys = sorted(groups)
    vals = [groups[k] for k in keys]
    labels = [datetime.fromisoformat(k + "-01").strftime("%b %y") for k in keys]
    top = int(np.argmax(vals))
    bars = ax.bar(labels, vals, color=[AMBER if i == top else TEAL for i in range(len(vals))], width=.6)
    ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=8, color=MUTED)
    ax.set_title("Monthly demand volume")
    ax.tick_params(axis="x", rotation=45)


def main():
    try:
        dash = get("/dashboard")
        alerts = get("/alerts")
        fc = get("/forecast", category="Serums", horizon=30)
        fc["category"] = "Serums"
    except urllib.error.URLError:
        print("\n  Backend not reachable. Start it first in another terminal:")
        print("  venv\\Scripts\\activate  →  uvicorn app.main:app --reload --port 8000\n")
        sys.exit(1)

    print("\nRetailPulse · rendering charts…")
    jobs = [("demand_trend.png", draw_trend, dash, (9, 4.4)),
            ("top_products.png", draw_products, dash, (9, 4.6)),
            ("forecast.png", draw_forecast, fc, (9, 4.4)),
            ("model_lab.png", draw_models, fc, (7.4, 4.4)),
            ("risk_map.png", draw_risk, alerts, (9, 4.6)),
            ("monthly.png", draw_monthly, dash, (9, 4.4))]
    for name, fn, data, size in jobs:
        fig, ax = new_fig(*size)
        fn(ax, data)
        save(fig, name)

    fig = plt.figure(figsize=(17, 9.6), dpi=160)
    fig.patch.set_facecolor(PAPER)
    gs = fig.add_gridspec(2, 3, wspace=.30, hspace=.42, left=.05, right=.97, top=.88, bottom=.07)
    panels = [(draw_trend, dash), (draw_forecast, fc), (draw_models, fc),
              (draw_products, dash), (draw_risk, alerts), (draw_monthly, dash)]
    for i, (fn, data) in enumerate(panels):
        ax = fig.add_subplot(gs[i // 3, i % 3])
        fn(ax, data)
        ax.title.set_fontsize(11)
    m = dash["metrics"]
    risk = sum(1 for x in alerts.get("alerts", []) if x["status"] in ("STOCKOUT_RISK", "HIGH"))
    txt = fig.add_subplot(gs[1, 2]); txt.axis("off")
    txt.set_title("Key figures", fontsize=11, fontweight="bold", color=INK, loc="left")
    lines = [
        f"Revenue (24 mo):  ₹{m['total_revenue']/100000:,.1f}L",
        f"Units sold:  {m['total_units']:,}",
        f"Avg daily demand:  {m['avg_daily_demand']:,.0f}",
        f"Top category:  {m['top_category']}",
        f"Best model:  {fc['best_model']}  (MAPE {fc['model_metrics'][fc['best_model']]['MAPE']}%)",
        f"30-day Serums forecast:  {fc['total_forecast']:,.0f} units",
        f"Products needing attention:  {risk}",
    ]
    txt.text(0, .92, "\n".join(lines), va="top", fontsize=10.5, color=INK, linespacing=2.0)
    fig.suptitle("RetailPulse — Skincare Retail Intelligence", fontsize=19, fontweight="bold", color=INK, y=.965)
    fig.text(.05, .915, "Prophet × Holt-Winters × XGBoost · live data · matplotlib + seaborn", fontsize=10, color=MUTED)
    save(fig, "presentation_sheet.png")
    print("\nDone. Open http://localhost:3000/analytics\n")


if __name__ == "__main__":
    main()
"""RetailPulse · live matplotlib + seaborn visuals for the forecast page."""
import io
import time
import threading
import json
import urllib.request
import urllib.parse
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
import seaborn as sns
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

router = APIRouter()
BASE = "http://127.0.0.1:8000/api"

PAPER, SURFACE = "#F4EFE2", "#FFFFFF"
INK, MUTED, LINE, GRID = "#232A35", "#5F6B7A", "#DFE5EC", "#E7EBF0"
VIOLET, TEAL, AMBER = "#6D4FC2", "#0E7490", "#D97706"
HUES = ["#6D4FC2", "#0E7490", "#D97706", "#E11D48", "#16A34A", "#2563EB", "#B45309"]
CMAP = LinearSegmentedColormap.from_list("butter", ["#FBF7EC", "#E8DFF7", "#B9A3E8", "#6D4FC2", "#3B2A78"])
WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

sns.set_theme(style="white", rc={
    "figure.facecolor": PAPER, "axes.facecolor": SURFACE, "savefig.facecolor": PAPER,
    "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": LINE,
    "xtick.color": MUTED, "ytick.color": MUTED, "grid.color": GRID,
    "axes.titleweight": "bold", "axes.titlesize": 12, "font.family": "DejaVu Sans",
    "axes.spines.top": False, "axes.spines.right": False,
})

_fc_cache = {}
_lock = threading.Lock()
_TTL = 600


def _forecast(category: str, horizon: int):
    key = (category, horizon)
    with _lock:
        hit = _fc_cache.get(key)
        if hit and time.time() - hit[0] < _TTL:
            return hit[1]
        url = BASE + "/forecast?" + urllib.parse.urlencode({"category": category, "horizon": horizon})
        with urllib.request.urlopen(url, timeout=240) as r:
            data = json.load(r)
        _fc_cache[key] = (time.time(), data)
        return data


def _hist_df(f):
    h = f["historical"]
    return pd.DataFrame({"date": pd.to_datetime([x["date"] for x in h]),
                         "units": [float(x["units_sold"]) for x in h]})


def _fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=150)
    ax.grid(axis="y", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    return fig, ax


def _png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf


def v_line(f):
    d = _hist_df(f)
    fd = pd.to_datetime(f["future_dates"])
    fig, ax = _fig(10.6, 4.2)
    ax.plot(d["date"], d["units"], color=TEAL, lw=1.8, label="Historical")
    ax.plot(fd, f["best_forecast"], color=VIOLET, lw=2.6, ls="--", label=f"Forecast · {f['best_model']}")
    ax.axvline(d["date"].iloc[-1], color=AMBER, ls=":", lw=1.6)
    ax.axvspan(d["date"].iloc[-1], fd[-1], color=VIOLET, alpha=.06)
    ax.text(d["date"].iloc[-1], ax.get_ylim()[1], " NOW", color=AMBER, fontsize=9, fontweight="bold", va="top")
    ax.set_title("Line · history → prediction")
    ax.legend(frameon=False, loc="upper left")
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(ax.xaxis.get_major_locator()))
    return _png(fig)


def v_bar(f):
    d = _hist_df(f).tail(56)
    hw = [float(d["units"].iloc[i:i + 7].sum()) for i in range(0, len(d), 7)]
    fw = [float(np.sum(f["best_forecast"][i:i + 7])) for i in range(0, len(f["best_forecast"]), 7)]
    labels = [f"W-{len(hw) - i}" for i in range(len(hw))] + [f"W+{i + 1}" for i in range(len(fw))]
    vals = hw + fw
    colors = [TEAL] * len(hw) + [VIOLET] * len(fw)
    fig, ax = _fig(5.5, 4.0)
    bars = ax.bar(labels, vals, color=colors, width=.62)
    ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=8, color=MUTED)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.set_title("Bar · weekly volume, actual vs forecast")
    ax.set_ylabel("units / week")
    ax.legend(handles=[Patch(color=TEAL, label="Actual weeks"), Patch(color=VIOLET, label="Forecast weeks")],
              frameon=False, loc="upper left", fontsize=8)
    ax.tick_params(axis="x", labelsize=8)
    return _png(fig)


def v_donut(f):
    d = _hist_df(f)
    share = d.groupby(d["date"].dt.dayofweek)["units"].sum().reindex(range(7)).fillna(0)
    fig, ax = plt.subplots(figsize=(5.5, 4.0), dpi=150)
    ax.pie(share.values, labels=WD, colors=HUES, autopct="%1.0f%%", pctdistance=.78,
           startangle=90, counterclock=False,
           wedgeprops=dict(width=.42, edgecolor=SURFACE, linewidth=2),
           textprops={"fontsize": 9, "color": INK, "fontweight": "bold"})
    ax.text(0, .08, f"{share.sum():,.0f}", ha="center", fontsize=15, fontweight="bold", color=INK)
    ax.text(0, -.14, "units · history", ha="center", fontsize=8.5, color=MUTED)
    ax.set_title("Pie · weekday demand share")
    return _png(fig)


def v_heatmap(f):
    d = _hist_df(f)
    d["m"] = d["date"].dt.month
    d["wd"] = d["date"].dt.dayofweek
    piv = d.pivot_table(index="m", columns="wd", values="units", aggfunc="mean").reindex(columns=range(7))
    piv.index = [MN[i - 1] for i in piv.index]
    fig, ax = plt.subplots(figsize=(5.5, 4.0), dpi=150)
    sns.heatmap(piv, ax=ax, cmap=CMAP, linewidths=.6, linecolor=PAPER,
                cbar_kws={"label": "avg units/day", "shrink": .85})
    ax.set_title("Heatmap · month × weekday rhythm")
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(rotation=0)
    return _png(fig)


def v_area(f):
    fut = np.array(f["best_forecast"], dtype=float)
    d = _hist_df(f).tail(len(fut))
    fig, ax = _fig(5.5, 4.0)
    x = np.arange(1, len(fut) + 1)
    ax.fill_between(x, np.cumsum(fut), color=VIOLET, alpha=.22)
    ax.plot(x, np.cumsum(fut), color=VIOLET, lw=2.4, label="Forecast buildup")
    if len(d):
        ax.plot(np.arange(1, len(d) + 1), np.cumsum(d["units"].values), color=TEAL, lw=1.8,
                ls="--", label="Recent actual pace")
    ax.set_title("Area · cumulative demand buildup")
    ax.set_xlabel("day of horizon")
    ax.set_ylabel("cumulative units")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    return _png(fig)


KINDS = {"line": v_line, "bar": v_bar, "donut": v_donut, "heatmap": v_heatmap, "area": v_area}


@router.get("/visuals/forecast-data")
def forecast_data(category: str = "Serums", horizon: int = 30):
    try:
        return _forecast(category, horizon)
    except Exception as e:
        raise HTTPException(503, f"Forecast engine unreachable: {e}")


@router.get("/visuals/forecast/{kind}")
def forecast_chart(kind: str, category: str = "Serums", horizon: int = 30):
    if kind not in KINDS:
        raise HTTPException(404, "Unknown chart kind")
    try:
        f = _forecast(category, horizon)
        return StreamingResponse(KINDS[kind](f), media_type="image/png",
                                 headers={"Cache-Control": "public, max-age=120"})
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Chart render failed: {e}")
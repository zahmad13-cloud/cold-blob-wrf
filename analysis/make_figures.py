"""Poster Figures 2-5 from the files written by the other analysis scripts.

    python analysis/make_figures.py

Fig 2  Control March 250 hPa wind speed (color) and height (contours)
Fig 3  2 m temperature change (color) and SLP change (contours), No Blob and Colder Blob minus Control
Fig 4  250 hPa wind speed change (color) with the Control's 250 hPa heights (contours)
Fig 5  daily blob-box mean SLP change through the whole run (gray = spin-up)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cartopy.crs as crs
from netCDF4 import Dataset
from wrf import get_cartopy, cartopy_xlim, cartopy_ylim

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blobbox
from paths import RUNS, OUT_DIR

plt.rcParams.update({"font.size": 18, "axes.titlesize": 22})
CASES = ["ctrl", "plus", "minus"]
PANELS = [("No Blob − Control", "plus"), ("Colder Blob − Control", "minus")]


def nice(x, ms=(1, 2, 2.5, 5)):
    """Smallest 'round' number (1, 2, 2.5, 5 x 10^k) that is >= x."""
    x = max(float(x), 1e-6)
    return min(m * 10.0 ** k for k in range(-3, 5) for m in ms if m * 10.0 ** k >= x)


def color_levels(vmax):
    """21 symmetric color levels spanning about +/- vmax."""
    return np.arange(-10, 11) * nice(vmax / 10, (1, 1.5, 2, 2.5, 3, 4, 5))


# map projection and extent from the WRF grid
nc = Dataset(RUNS["ctrl"] / "wrfout_d01_2015-03-01_00:00:00")
proj = get_cartopy(wrfin=nc)
xlim, ylim = cartopy_xlim(wrfin=nc), cartopy_ylim(wrfin=nc)
pc = crs.PlateCarree()
bx, by = blobbox.outline()

M = {k: xr.open_dataset(OUT_DIR / f"march_mean_{k}.nc") for k in CASES}
J = {k: xr.open_dataset(OUT_DIR / f"march_jet_{k}.nc") for k in CASES}
Z = {k: xr.open_dataset(OUT_DIR / f"march_z250_{k}.nc") for k in CASES}
lats, lons = M["ctrl"].XLAT.values, M["ctrl"].XLONG.values


def frame(ax, title):
    ax.coastlines("50m", linewidth=0.8)
    ax.plot(bx, by, color="k", linewidth=2, transform=pc)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_title(title)


def height_levels(z):
    return np.arange(np.floor(np.nanmin(z) / 60) * 60, np.nanmax(z) + 60, 60)


def two_panel(F, fvar, L, lvar, label, fname, absolute=False):
    """Color = change in F[fvar]; contours = change in L[lvar], or the Control's L[lvar] if absolute."""
    d = {k: (F[k][fvar] - F["ctrl"][fvar]).values for _, k in PANELS}
    levels = color_levels(np.nanpercentile(np.abs(np.concatenate([v.ravel() for v in d.values()])), 99))
    if absolute:
        z = L["ctrl"][lvar].values
        llev, ld = height_levels(z), {k: z for _, k in PANELS}
    else:
        ld = {k: (L[k][lvar] - L["ctrl"][lvar]).values for _, k in PANELS}
        step = nice(np.nanpercentile(np.abs(np.concatenate([v.ravel() for v in ld.values()])), 99) / 4)
        llev = [v for v in np.arange(-10, 11) * step if v != 0]   # negative contours draw dashed
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.5), subplot_kw={"projection": proj})
    for ax, (title, k) in zip(axes, PANELS):
        # transform_first avoids mis-filled contours on the projected WRF grid
        cf = ax.contourf(lons, lats, d[k], levels=levels, cmap="RdBu_r", extend="both",
                         transform_first=True, transform=pc)
        cs = ax.contour(lons, lats, ld[k], levels=llev, colors="k", linewidths=1.6,
                        transform_first=True, transform=pc)
        ax.clabel(cs, fmt="%d" if absolute else "%g", fontsize=13)
        frame(ax, title)
    fig.colorbar(cf, ax=axes, orientation="horizontal", shrink=0.7, pad=0.06, label=label)
    fig.savefig(OUT_DIR / fname, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", fname)


# Fig 2: Control jet (sequential colormap for a field that is not a difference)
fig = plt.figure(figsize=(10, 7.5))
ax = plt.axes(projection=proj)
cf = ax.contourf(lons, lats, J["ctrl"]["WSPD250"].values, levels=np.arange(0, 75, 5), cmap="YlGnBu",
                 extend="max", transform_first=True, transform=pc)
z = Z["ctrl"]["Z250"].values
cs = ax.contour(lons, lats, z, levels=height_levels(z), colors="0.25", linewidths=1.2,
                transform_first=True, transform=pc)
ax.clabel(cs, fmt="%d", fontsize=12)
frame(ax, "Control: March 250 hPa wind and height")
plt.colorbar(cf, ax=ax, shrink=0.75, label="250 hPa wind speed (m/s)")
fig.savefig(OUT_DIR / "fig2_control_jet.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("saved fig2_control_jet.png")

# Figs 3 and 4: changes (diverging colormap)
two_panel(M, "T2", M, "SLP", "Color: 2 m temperature change (K).  Contours: SLP change (hPa), dashed = lower",
          "fig3_t2_slp_change.png")
two_panel(J, "WSPD250", Z, "Z250", "Color: 250 hPa wind speed change (m/s).  Contours: Control 250 hPa height (m)",
          "fig4_jet_change.png", absolute=True)

# Fig 5: daily blob-box mean SLP change
df = pd.read_csv(OUT_DIR / "box_timeseries.csv", parse_dates=["time"])
df["day"] = df["time"].dt.floor("D")
daily = df.groupby(["run", "day"])["slp_box"].mean().unstack("run")
fig, ax = plt.subplots(figsize=(16, 5.5))
ax.axvspan(pd.Timestamp("2015-02-22"), pd.Timestamp("2015-03-01"), color="0.9", label="Spin-up")
for k, lab, col in [("plus", "No Blob − Control", "#C2551F"), ("minus", "Colder Blob − Control", "#2F6F9F")]:
    ax.plot(daily.index, daily[k] - daily["ctrl"], color=col, linewidth=3, label=lab)
ax.axhline(0, color="k", linewidth=0.8)
ax.set_ylabel("Box-mean SLP change (hPa)")
ax.legend(fontsize=16, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
fig.autofmt_xdate()
fig.savefig(OUT_DIR / "fig5_slp_timeseries.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("saved fig5_slp_timeseries.png")

"""Figure 1: ERA5 March 2015 SST anomaly (vs. the 1991-2020 March median) with the blob box.

    python setup/sst_anomaly_map.py

Also prints the mean March 2015 anomaly inside the box. Needs access to ERA5 (see paths.py).
"""
import glob
import sys
from pathlib import Path

import numpy as np
import xarray as xr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blobbox
from paths import ERA5_SST, OUT_DIR

REGION = dict(lat_min=35, lat_max=72, lon_min=-65, lon_max=5)


def month_mean(y, m):
    """Mean SST (K) for one month, cut to REGION, on -180..180 longitudes."""
    sst = xr.open_mfdataset(sorted(glob.glob(ERA5_SST.format(y=y, m=m))))["SSTK"]
    sst = sst.sel(time=sst.time.dt.hour == 0)
    sst = sst.assign_coords(longitude=((sst.longitude + 180) % 360) - 180).sortby("longitude")
    sst = sst.sel(latitude=slice(REGION["lat_max"], REGION["lat_min"]),   # ERA5 latitude runs north to south
                  longitude=slice(REGION["lon_min"], REGION["lon_max"]))
    return sst.mean("time").load()


median = xr.concat([month_mean(y, 3) for y in range(1991, 2021)], "year").median("year")
anom = month_mean(2015, 3) - median

lon2d, lat2d = np.meshgrid(anom.longitude, anom.latitude)
ok = blobbox.inside(lon2d, lat2d) & np.isfinite(anom.values)
w = np.cos(np.deg2rad(lat2d))[ok]
print(f"Mean March 2015 SST anomaly inside the blob box: {(anom.values[ok] * w).sum() / w.sum():+.2f} K")

fig, ax = plt.subplots(figsize=(10, 7))
anom.plot(ax=ax, cmap="RdBu_r", vmin=-2.5, vmax=2.5, cbar_kwargs={"label": "SST anomaly (K)"})
xs, ys = blobbox.outline()
ax.plot(xs, ys, color="purple", lw=3, label="Blob box (where SST is changed)")
ax.set_title("ERA5 SST anomaly, March 2015 vs 1991-2020 March median")
ax.legend(loc="lower left")
out = OUT_DIR / "fig1_sst_anomaly_box.png"
fig.savefig(out, dpi=150, bbox_inches="tight")
print("saved", out)

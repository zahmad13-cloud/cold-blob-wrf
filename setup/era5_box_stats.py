"""Year-to-year spread of blob-box SST in ERA5, used to size the test-case SST change.

    python setup/era5_box_stats.py --months 3

For 1991-2020, computes each year's area-weighted box-mean SST for the chosen months and prints
its standard deviation (1 sigma), alongside how far 2015 sat from the 1991-2020 median pattern.
The +/-1.1 K test cases are about the size of the 2015 anomaly (roughly 2 sigma).
"""
import argparse
import glob
import sys
from pathlib import Path

import numpy as np
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blobbox
from paths import ERA5_SST

lons, lats = zip(*blobbox.POLY)
REGION = dict(lat_min=min(lats) - 1, lat_max=max(lats) + 1, lon_min=min(lons) - 1, lon_max=max(lons) + 1)


def monthly_mean(year, month):
    files = sorted(glob.glob(ERA5_SST.format(y=year, m=month)))
    if not files:
        raise FileNotFoundError(f"no ERA5 SST files for {year}-{month:02d}; check ERA5_SFC in paths.py")
    sst = xr.open_mfdataset(files)["SSTK"]
    sst = sst.sel(time=sst.time.dt.hour == 0)
    sst = sst.assign_coords(longitude=((sst.longitude + 180) % 360) - 180).sortby("longitude")
    sst = sst.sel(latitude=slice(REGION["lat_max"], REGION["lat_min"]),
                  longitude=slice(REGION["lon_min"], REGION["lon_max"]))
    return sst.mean("time").load()


p = argparse.ArgumentParser()
p.add_argument("--months", type=int, nargs="+", default=[3])
a = p.parse_args()
years = list(range(1991, 2021))   # includes 2015

fields = xr.concat([xr.concat([monthly_mean(y, m) for m in a.months], "m").mean("m") for y in years],
                   "year").assign_coords(year=years)
lon2d, lat2d = np.meshgrid(fields.longitude, fields.latitude)
mask = blobbox.inside(lon2d, lat2d) & np.all(np.isfinite(fields.values), axis=0)
w = np.cos(np.deg2rad(lat2d))[mask]

vals = fields.values[:, mask]                        # (year, ocean points inside the box)
median = np.median(vals, axis=0)
box_means = (vals * w).sum(1) / w.sum()
median_box = float((median * w).sum() / w.sum())

i15 = years.index(2015)
print(f"Months {a.months}, {mask.sum()} ocean points in the box")
print(f"1991-2020 median-pattern box mean: {median_box - 273.15:.2f} C")
print(f"2015 box mean minus median: {box_means[i15] - median_box:+.2f} K")
print(f"1 sigma of the box-mean SST, 1991-2020: {box_means.std(ddof=1):.2f} K")

"""March-mean 250 hPa height and the 6-hourly blob-box time series for each case.

    python analysis/z250_and_box_series.py

Writes:
  march_z250_<case>.nc   March-mean 250 hPa geopotential height (Z250), skipping Mar 15 00 UTC
  box_timeseries.csv     blob-box mean SLP and T2 at every output time, spin-up included
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
import wrf
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blobbox
from paths import RUNS, OUT_DIR

SKIP = np.datetime64("2015-03-15T00:00:00")
M0, M1 = np.datetime64("2015-03-01"), np.datetime64("2015-04-01")

rows = []
for name, d in RUNS.items():
    files = sorted(glob.glob(str(d / "wrfout_d01_2015-*")))
    zsum, n, inbox = None, 0, None
    for f in files:
        nc = Dataset(f)
        if inbox is None:
            lat, lon = np.asarray(nc["XLAT"][0]), np.asarray(nc["XLONG"][0])
            inbox = blobbox.inside(lon, lat)
        times = np.atleast_1d(wrf.extract_times(nc, wrf.ALL_TIMES))
        for t, tm in enumerate(times):
            slp = wrf.to_np(wrf.getvar(nc, "slp", timeidx=t))
            t2 = np.asarray(nc["T2"][t], dtype="f8")
            rows.append(dict(run=name, time=pd.Timestamp(tm),
                             slp_box=float(slp[inbox].mean()), t2_box=float(t2[inbox].mean())))
            if M0 <= tm < M1 and tm != SKIP:
                z = wrf.getvar(nc, "z", timeidx=t)
                p = wrf.getvar(nc, "pressure", timeidx=t)
                z250 = wrf.to_np(wrf.interplevel(z, p, 250))
                zsum = z250.copy() if zsum is None else zsum + z250
                n += 1
        nc.close()
    dims = ("south_north", "west_east")
    xr.Dataset({"Z250": (dims, zsum / n)}, coords={"XLAT": (dims, lat), "XLONG": (dims, lon)}
               ).to_netcdf(OUT_DIR / f"march_z250_{name}.nc")
    print(f"{name}: {len(files)} files, {n} March times")

pd.DataFrame(rows).to_csv(OUT_DIR / "box_timeseries.csv", index=False)
print("saved box_timeseries.csv")

"""March 2015 mean 250 hPa (jet-level) winds for each case.

    python analysis/march_jet.py

Interpolates earth-relative winds to 250 hPa at every March output time (except Mar 15 00 UTC,
same as march_means.py) and writes march_jet_<case>.nc with U250, V250, and WSPD250.
"""
import glob
import sys
from pathlib import Path

import numpy as np
import xarray as xr
import wrf
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import RUNS, OUT_DIR

SKIP = np.datetime64("2015-03-15T00:00:00")

for name, d in RUNS.items():
    files = sorted(glob.glob(str(d / "wrfout_d01_2015-03-*")))
    sums, n = {}, 0
    for f in files:
        nc = Dataset(f)
        times = np.atleast_1d(wrf.extract_times(nc, wrf.ALL_TIMES))
        for t, tm in enumerate(times):
            if tm == SKIP:
                continue
            p = wrf.getvar(nc, "pressure", timeidx=t)
            uv = wrf.getvar(nc, "uvmet", timeidx=t, units="m s-1")   # earth-relative winds
            u = wrf.to_np(wrf.interplevel(uv[0], p, 250))
            v = wrf.to_np(wrf.interplevel(uv[1], p, 250))
            for k, val in {"U250": u, "V250": v, "WSPD250": np.hypot(u, v)}.items():
                sums[k] = sums.get(k, 0) + val
            n += 1
        if f == files[0]:
            lat, lon = np.asarray(nc["XLAT"][0]), np.asarray(nc["XLONG"][0])
        nc.close()
    dims = ("south_north", "west_east")
    ds = xr.Dataset({k: (dims, v / n) for k, v in sums.items()},
                    coords={"XLAT": (dims, lat), "XLONG": (dims, lon)})
    ds.to_netcdf(OUT_DIR / f"march_jet_{name}.nc")
    print(f"{name}: {len(files)} files, {n} times averaged")

"""March 2015 mean surface and mid-level fields for each case.

    python analysis/march_means.py

Averages every 6-hourly output time in March (except Mar 15 00 UTC, see SKIP) and writes
march_mean_<case>.nc with SST, LH, HFX, total heat flux (THF = LH + HFX), T2, SLP,
earth-relative 10 m winds (U10E, V10E, WSPD10), and 850 / 500 hPa heights.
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

# Mar 15 00 UTC was written at a restart and held stale SST in one run, so it is left out of
# every case; that way all three March means use exactly the same times.
SKIP = np.datetime64("2015-03-15T00:00:00")
RAW = ["SST", "LH", "HFX", "T2"]

for name, d in RUNS.items():
    files = sorted(glob.glob(str(d / "wrfout_d01_2015-03-*")))
    sums, n = {}, 0
    for f in files:
        nc = Dataset(f)
        times = np.atleast_1d(wrf.extract_times(nc, wrf.ALL_TIMES))
        for t, tm in enumerate(times):
            if tm == SKIP:
                continue
            fld = {v: np.asarray(nc[v][t], dtype="f8") for v in RAW}
            fld["THF"] = fld["LH"] + fld["HFX"]
            fld["SLP"] = wrf.to_np(wrf.getvar(nc, "slp", timeidx=t))
            uv = wrf.to_np(wrf.getvar(nc, "uvmet10", timeidx=t, units="m s-1"))
            fld["U10E"], fld["V10E"] = uv[0], uv[1]
            fld["WSPD10"] = np.hypot(uv[0], uv[1])
            z = wrf.getvar(nc, "z", timeidx=t)
            p = wrf.getvar(nc, "pressure", timeidx=t)
            fld["Z850"] = wrf.to_np(wrf.interplevel(z, p, 850))
            fld["Z500"] = wrf.to_np(wrf.interplevel(z, p, 500))
            for k, v in fld.items():
                sums[k] = sums.get(k, 0) + v
            n += 1
        if f == files[0]:
            lat, lon = np.asarray(nc["XLAT"][0]), np.asarray(nc["XLONG"][0])
        nc.close()
    dims = ("south_north", "west_east")
    ds = xr.Dataset({k: (dims, v / n) for k, v in sums.items()},
                    coords={"XLAT": (dims, lat), "XLONG": (dims, lon)})
    ds.attrs["n_times"] = n
    ds.to_netcdf(OUT_DIR / f"march_mean_{name}.nc")
    print(f"{name}: {len(files)} files, {n} times averaged")

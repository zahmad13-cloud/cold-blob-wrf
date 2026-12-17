"""Check that the SST edit landed where intended in the WRF output.

    python setup/check_sst.py

For a few output times, prints the mean SST change inside the box for each test case
and how many ocean points far outside the box (beyond the taper) changed by more than 0.05 K.
That count should be zero, apart from points next to sea ice.
"""
import sys
from pathlib import Path

import numpy as np
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blobbox
from paths import RUNS

TIMES = ["2015-03-01_00:00:00", "2015-03-16_00:00:00", "2015-03-31_00:00:00"]

for t in TIMES:
    name = f"wrfout_d01_{t}"
    c = Dataset(RUNS["ctrl"] / name)
    lat, lon, ocean = c["XLAT"][0], c["XLONG"][0], c["LANDMASK"][0] == 0
    inside = blobbox.inside(lon, lat) & ocean
    far = (blobbox.dist_outside(lon, lat) > blobbox.TAPER) & ocean
    print(name)
    for case in ["plus", "minus"]:
        d = Dataset(RUNS[case] / name)
        diff = d["SST"][0] - c["SST"][0]
        ice = (c["SEAICE"][0] > 0) | (d["SEAICE"][0] > 0)
        bad = far & (np.abs(diff) > 0.05)
        print(f"  {case}: mean change inside box {diff[inside].mean():+.2f} K; "
              f"far points changed {bad.sum()} of {far.sum()} ({(bad & ice).sum()} next to sea ice)")
        d.close()
    c.close()

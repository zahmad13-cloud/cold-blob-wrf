"""Table 2: March-mean change averaged over the blob box (case minus Control).

    python analysis/box_table.py
"""
import sys
from pathlib import Path

import numpy as np
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blobbox
from paths import OUT_DIR

ROWS = [("SST (K)", "mean", "SST"), ("Heat flux (W m-2)", "mean", "THF"), ("2 m temp. (K)", "mean", "T2"),
        ("Sea-level pressure (hPa)", "mean", "SLP"), ("10 m wind (m s-1)", "mean", "WSPD10"),
        ("500 hPa height (m)", "mean", "Z500"), ("250 hPa wind (m s-1)", "jet", "WSPD250")]

F = {(kind, k): xr.open_dataset(OUT_DIR / f"march_{kind}_{k}.nc")
     for kind in ("mean", "jet") for k in ("ctrl", "plus", "minus")}
ref = F[("mean", "ctrl")]
inbox = blobbox.inside(ref.XLONG.values, ref.XLAT.values)

print(f"{'Box-mean change':26s}{'No Blob':>10s}{'Colder':>10s}")
for label, kind, var in ROWS:
    c = F[(kind, "ctrl")][var].values
    vals = [np.nanmean((F[(kind, k)][var].values - c)[inbox]) for k in ("plus", "minus")]
    print(f"{label:26s}{vals[0]:+10.2f}{vals[1]:+10.2f}")

"""Make a test case by changing the SST in the blob box of a COPY of the Control met_em files.

    cp -r met_em_control met_em_no_blob
    python setup/edit_sst.py met_em_no_blob --delta 1.1        # No Blob
    cp -r met_em_control met_em_colder_blob
    python setup/edit_sst.py met_em_colder_blob --delta -1.1   # Colder Blob

The files are edited in place. Only open-ocean points change (LANDMASK == 0 and no sea ice).
The full change applies inside the box and fades to zero over blobbox.TAPER degrees outside it.
SST and SKINTEMP both change, and nothing is cooled below the freezing point of seawater.
Run real.exe on the edited files afterwards.
"""
import argparse
import glob
import os
import sys
from pathlib import Path

import numpy as np
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import blobbox

FREEZE_K = 271.35

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("metem_dir", help="folder of met_em.d01.*.nc files to edit in place")
p.add_argument("--delta", type=float, required=True, help="SST change inside the box (K)")
a = p.parse_args()

files = sorted(glob.glob(os.path.join(a.metem_dir, "met_em.d01.*.nc")))
if not files:
    sys.exit(f"no met_em.d01.*.nc files in {a.metem_dir}")

base_w = None
for f in files:
    with Dataset(f, "r+") as ds:
        ocean = ds["LANDMASK"][0] == 0
        if "SEAICE" in ds.variables:
            ocean &= ds["SEAICE"][0] < 0.01
        if base_w is None:
            base_w = blobbox.weights(ds["XLONG_M"][0], ds["XLAT_M"][0])
        w = base_w * ocean
        for var in ["SST", "SKINTEMP"]:
            old = ds[var][0]
            new = np.where(w > 0, np.maximum(old + w * a.delta, FREEZE_K), old)
            ds[var][0] = new
        print(f"edited {os.path.basename(f)}  (mean SST change inside box {float((new - old)[w == 1].mean()):+.2f} K)")

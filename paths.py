"""Where the model output, ERA5 data, and analysis output live. Set these with environment variables.

COLDBLOB_RUNS  folder holding one WRF run directory per case: control/, no_blob/, colder_blob/
COLDBLOB_OUT   folder for the March-mean files, the box time series, and figures (default: ./output)
ERA5_SFC       ERA5 surface analysis folder (default: the NCAR RDA copy on Derecho/Casper)
"""
import os
from pathlib import Path

RUNS_DIR = Path(os.environ.get("COLDBLOB_RUNS", "runs"))
OUT_DIR = Path(os.environ.get("COLDBLOB_OUT", "output"))
OUT_DIR.mkdir(parents=True, exist_ok=True)

ERA5_SFC = os.environ.get("ERA5_SFC", "/glade/campaign/collections/rda/data/d633000/e5.oper.an.sfc")
ERA5_SST = ERA5_SFC + "/{y}{m:02d}/*128_034_sstk*.nc"

# case key -> WRF run directory
RUNS = {
    "ctrl": RUNS_DIR / "control",       # real 2015 SST
    "plus": RUNS_DIR / "no_blob",       # +1.1 K in the blob box
    "minus": RUNS_DIR / "colder_blob",  # -1.1 K in the blob box
}

# The Atmospheric Impact of the 2015 North Atlantic Cold Blob

WRF experiments testing how the record-cold 2015 North Atlantic "cold blob" affected surface heat flux, sea-level pressure, winds, and the jet stream in March 2015.

University of Maryland FIRE (First-Year Innovation & Research Experience), Climate Computing stream, Fall 2026.
**Team:** Zayan Ahmad, Juan Hernandez-Diaz, Paul Huynh, Ermal Thaqi · **Advisor:** Dr. Sara T. Strey

![Fig. 4: 250 hPa wind speed change](figures/fig4_jet_change.png)

## Research question

Most studies ask how the atmosphere created the cold blob. We asked the reverse: how did the 2015 cold blob affect sea-level pressure, winds, and the jet stream in March 2015, and does a colder blob cause a larger change?

## Experiment design

| | |
|---|---|
| Model | WRF-ARW v4 on NCAR Derecho |
| Grid | 10 km, 550 × 450 points, North Atlantic |
| Forcing | ERA5 boundary conditions; SST updated every 6 h |
| Period | Feb 22 – Apr 1, 2015 (first week = spin-up; results are March 1–31 means) |
| Physics | Thompson microphysics, Tiedtke cumulus, MYNN2 PBL, MYNN surface layer, RRTMG radiation, Noah land surface |

Three runs that differ **only** in the SST inside the blob box (ocean points only, faded to zero over 3° outside the box):

| Case | SST change in box |
|---|---|
| Control | real 2015 SST |
| No Blob | +1.1 K (about the size of the 2015 anomaly, ~2σ) |
| Colder Blob | −1.1 K |

## Key results (blob-box March means, case minus Control)

| | No Blob | Colder Blob |
|---|---|---|
| Upward heat flux (W m⁻²) | +25.0 | −20.1 |
| 2 m temperature (K) | +0.69 | −0.75 |
| Sea-level pressure (hPa) | −0.76 | +0.02 |
| 250 hPa wind (m s⁻¹) | +0.28 | +0.64 |

- The blob cooled the air above it and raised sea-level pressure by about 1 hPa over and north of the box.
- At 250 hPa, both cases sped up winds on the jet's southern side and slowed them on its northern side, so the jet shifted slightly south.
- Day to day, a colder blob raised pressure in early March but not after mid-March.

Full poster: [poster/cold_blob_poster.pdf](poster/cold_blob_poster.pdf)

## Repository layout

| File | What it does |
|---|---|
| `blobbox.py` | The blob box polygon and the 3° fade used by every script |
| `paths.py` | Where the model output, ERA5 data, and outputs live (set by environment variables) |
| `setup/era5_box_stats.py` | Year-to-year spread of box-mean SST in ERA5 (sizes the ±1.1 K change) |
| `setup/sst_anomaly_map.py` | Fig. 1: March 2015 SST anomaly with the blob box |
| `setup/edit_sst.py` | Makes a test case by changing SST in the box of copied `met_em` files |
| `setup/check_sst.py` | Confirms the SST change landed only where intended |
| `wrf/namelist.input`, `wrf/run_wrf.pbs` | WRF configuration and Derecho job script (see `wrf/README.md`) |
| `analysis/march_means.py` | March means of surface and mid-level fields |
| `analysis/march_jet.py` | March-mean 250 hPa winds |
| `analysis/z250_and_box_series.py` | March-mean 250 hPa height and the 6-hourly blob-box time series |
| `analysis/box_table.py` | Table 2: box-mean changes |
| `analysis/make_figures.py` | Figs. 2–5 |

## Workflow

```bash
# 1. Run WPS for Feb 22 – Apr 1, 2015 with ERA5 to make the Control met_em files
# 2. Make the two test cases
cp -r met_em_control met_em_no_blob;     python setup/edit_sst.py met_em_no_blob --delta 1.1
cp -r met_em_control met_em_colder_blob; python setup/edit_sst.py met_em_colder_blob --delta -1.1
# 3. Run real.exe and wrf.exe for each case (wrf/)
# 4. Point the analysis at the run directories and run it
export COLDBLOB_RUNS=/path/to/runs        # contains control/, no_blob/, colder_blob/
python setup/check_sst.py
python analysis/march_means.py
python analysis/march_jet.py
python analysis/z250_and_box_series.py
python analysis/box_table.py
python analysis/make_figures.py           # figures go to ./output (or $COLDBLOB_OUT)
```

Model output is not included (it is hundreds of GB).

> These scripts were reorganized for this repository after the project ended and haven't been re-run in this form yet. The original versions produced the poster figures.

## Requirements

```bash
conda env create -f environment.yml
conda activate coldblob
```

## Acknowledgments

High-performance computing support from Derecho (doi:10.5065/qx9a-pg09), provided by NCAR's Computational and Information Systems Laboratory, sponsored by the National Science Foundation. ERA5 data from the Copernicus Climate Change Service (Hersbach et al., 2020).

Some of the scripts were developed with help from AI tools and were reviewed and run by the team.

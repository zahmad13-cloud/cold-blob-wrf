# WRF configuration

`namelist.input` is the configuration shared by all three cases. The cases differ only in their input SST (see `setup/edit_sst.py`).

- **Run length:** Feb 22 – Apr 1, 2015 (38 days). The first week is spin-up.
- **Grid and time step:** 10 km grid, 550 × 450 points, 45 levels, 45 s time step.
- **Output and SST:** 6-hourly output; SST read from `wrflowinp` every 6 h (`sst_update = 1`).
- **Physics:** Thompson microphysics (8), Tiedtke cumulus (6), MYNN2 PBL (5), MYNN surface layer (5), RRTMG LW/SW (4), Noah land surface (2).
- **Stability:** `w_damping = 1`, which keeps strong vertical motion from crashing the run.

## Running on Derecho

`run_wrf.pbs` submits `wrf.exe` on 2 nodes. Fill in your allocation code, then run `qsub run_wrf.pbs` from the run directory.

Derecho's `main` queue caps jobs at 12 hours, which is shorter than a full run. The namelist writes a restart file every 7 days (`restart_interval = 10080`). If a job runs out of time, set these in the namelist:

- `restart = .true.`
- `start_month` and `start_day` to the date of the last restart file
- `run_days` to the days remaining

Then resubmit the job.

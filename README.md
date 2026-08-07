# nc-euro24

This is a study of close-range contacts associated with mass gathering events (MGEs) — football matches, concerts, festivals and fairs — based on anonymized GPS location data from ~350,000 mobile phone users in Germany, April–August 2024. The manuscript draft lives in [`draft/`](draft/) (not tracked in this public repo); the analysis pipeline here reproduces every figure and supplementary table in it.

This README is a walkthrough for reproducing those figures and tables. For conventions, data schemas, and methodology notes aimed at someone *extending* this codebase (adding a new notebook, a new figure), see [`CLAUDE.md`](CLAUDE.md) instead — this file is reproduction-focused.

## AI assistance disclosure

The data analysis, all analysis code, and the manuscript itself were designed and written entirely by the human authors, without AI assistance. After that work was complete, an AI coding assistant (Claude) was used to clean up the already-finished analysis notebooks for readability — renaming variables, removing dead code, deduplicating repeated boilerplate, adding explanatory comments — to close a couple of gaps where a notebook's code no longer regenerated data or panels that were already part of the published figures/dataset (e.g. a missing metadata export, a figure panel that could no longer be reproduced from the checked-in code), and to write/maintain this README and `CLAUDE.md`. Most of this work was verified to reproduce the same figures, tables, and data outputs as the original code and already-published artifacts (byte-identical, or accounting for a few known sources of harmless non-determinism in some plotting libraries — see `CLAUDE.md`), with no scientific content, computation, or result altered.

One exception: this process also surfaced a genuine bug in the Germany-wide contact-counting step (device pairs meeting more than once on the same day, at slightly different exact coordinates within the same spatial tile, were counted as multiple unique pairs instead of one). The human authors confirmed the bug and directed the correction; the AI assistant then implemented and verified it. This changed Germany-scope contact counts by roughly 30–40% and updated the affected results (Fig S4, the Germany half of Table S3, and the Germany-scope panel of Fig 2 and Fig S6) accordingly — no qualitative conclusion changed anywhere (no significance flips, no ranking changes, same event-day patterns). See `CLAUDE.md`'s "Corrected: Germany-wide `contacts_unique`..." section for the full account.

## Quick facts

- **The PostgreSQL database this pipeline originally queried no longer exists.** Three notebooks (`00_metadata.ipynb`, `01_data.ipynb`, `15_data_zenodo.ipynb` for its now-dead DB-touching cells only — see below) can never be re-executed from scratch again, by anyone. Everything else is fully reproducible from the pre-processed data already in [`data/`](data/).
- If you're reproducing the paper's figures rather than extending the pipeline, you almost certainly want to **start at notebook `02`**, not `00`.
- Data is deposited on Zenodo: [10.5281/zenodo.19726145](https://doi.org/10.5281/zenodo.19726145). If you don't have repo-internal access to the full dataset, download that deposit and unzip it into [`data/`](data/) — see [`data/README.md`](data/README.md). It's an anonymized export (hashed device IDs, a few internal columns dropped) built by `15_data_zenodo.ipynb`, but it's enough to reproduce every figure and table in notebooks `02`–`14` byte-for-byte (one small caveat for `11`, noted there).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace <notebook>.ipynb   # headless run
# or: jupyter lab, and run cells interactively
```

Notebooks are meant to be run from the repo root (they use paths like `data/fig1/...` relative to it) with a kernel that has the venv above active.

## Pipeline overview

```
sql/  ─────────────────┐
                        ▼
             (live DB, now gone)
                        │
     ┌──────────────────┴───────────────────┐
     ▼                                       ▼
00_metadata.ipynb                    01_data.ipynb
(panel/event/stadium metadata)       (co-location contacts)
     │                                       │
     └──────────────┬────────────────────────┘
                     ▼
              data/metadata, data/fig1-6, data/figs1
                     │
     ┌───────────────┼──────────────────────────────┐
     ▼               ▼                               ▼
02-14_*.ipynb   15_data_zenodo.ipynb            (this is where you
(figures/tables  (public data export,            almost certainly
 for the paper)   no DB needed)                  want to start)
     │                     │
     ▼                     ▼
  plots/                data_zenodo/
```

`00` and `01` query the (now dead) database and write their results to `data/`. Every other notebook reads only from `data/` (or `data/metadata`) and needs no database access at all — including `15_data_zenodo.ipynb`, which despite its position in the pipeline has no DB dependency (it just re-shapes files already in `data/` for public release).

The Zenodo deposit's contents are exactly what's under `data_zenodo/` locally, just uploaded under the name `data/` — so downloading and unzipping it *is* seeding your own `data/` folder, for anyone who doesn't have the original internal dataset.

## Reproducing the figures (notebooks 02–14)

Run in numeric order; a couple of notebooks in the middle only exist to compute values another notebook later hardcodes (noted below). Each notebook's own header comment and per-cell comments explain what it's doing; this table is the map.

| notebook | produces | notes |
|---|---|---|
| [`02_figs1.ipynb`](02_figs1.ipynb) | Fig S1 | interactive per-city maps of raw pings, 5 cities × 2 days each (an MGE day and its non-event baseline 7 days earlier, per the figure's left/right panels); output is manually exported (screenshots), not a saved file |
| [`03_fig1_figs3_figs4.ipynb`](03_fig1_figs3_figs4.ipynb) | Fig 1, S3, S4 | host-city and Germany-wide detrended contact-rate time series |
| [`04_tabs2_tabs3.ipynb`](04_tabs2_tabs3.ipynb) | Table S2, S3 | MGE vs. non-MGE significance tests, across co-location resolutions |
| [`05_figs5.ipynb`](05_figs5.ipynb) | Fig S5 (schematic panels) | synthetic lattice-vs-complete-graph illustration; no data dependency |
| [`06_figs5_tabs4.ipynb`](06_figs5_tabs4.ipynb) | Fig S5 (data panels), Table S4 | fits the sampling-bias scaling model (city & stadium regressions); **the resulting exponents are hardcoded into notebook 07** |
| [`07_fig2_figs6_tabs8.ipynb`](07_fig2_figs6_tabs8.ipynb) | Fig 2, S6 | bias-corrected contact-rate ranking across MGE types, using the exponents from `06` |
| [`08_fig3_tabs7.ipynb`](08_fig3_tabs7.ipynb) | Fig 3 | hourly contacts around EURO 2024 matches with German participation |
| [`09_fig4_figs9_tabs8.ipynb`](09_fig4_figs9_tabs8.ipynb) | Fig 4, S9 | contact-setting clustering, host cities, EURO 2024 German matches |
| [`10_figs7_tabs7.ipynb`](10_figs7_tabs7.ipynb) | Fig S7 | hourly contacts around a non-football MGE (Rammstein concert by default; swap in the commented-out DoKomi option to reproduce the fair case) |
| [`11_figs8.ipynb`](11_figs8.ipynb) | Fig S8 | worked example of OSM reverse-geocoding for one contact; static plot + interactive map, no saved file |
| [`12_figs10.ipynb`](12_figs10.ipynb) | Fig S10 | schematic: example recurrent vs. random contact heatmap |
| [`13_fig5_figs11_tabs9_tabs10.ipynb`](13_fig5_figs11_tabs9_tabs10.ipynb) | Fig 5, S11, Table S9, S10 | recurrent/random contact classification, home-to-home ("small-world") distances, statistical tests |
| [`14_fig6_figs12_figs13.ipynb`](14_fig6_figs12_figs13.ipynb) | Fig 6, S12, S13 | nationwide OSM-point contact clustering, focused on the ESP–GER semifinal (July 5, 2024) |

**Note on table numbering:** the `tabsN` suffixes above name a *notebook*, and were assigned at some point against a version of the manuscript's table numbering — the current `draft/si.tex` numbers some supplementary tables one off from what several filenames suggest (S7 and S8 look swapped between notebooks 07/08/10; S9/S10/S11 look shifted by one in 09/13). The notebook filenames haven't been touched to fix this — see the "Known discrepancy" note in `CLAUDE.md` before trusting a `tabsN` filename as the literal table number in the current draft.

**Note on a data correction:** `01_data.ipynb`'s Germany-wide contact-counting had a bug (see the AI assistance disclosure above), now fixed. If you have an older copy of this repo or the Zenodo deposit, Fig S4, the Germany half of Table S3, and the Germany-scope panel of Fig 2/Fig S6 will look ~30–40% different (in Germany-scope numbers only — host-city and host-venue numbers are unaffected) from what an older checkout produces. See `CLAUDE.md`'s "Corrected: Germany-wide `contacts_unique`..." section for the full account.

Every one of these notebooks reads only from `data/` — no database, no notebook-to-notebook execution order dependency beyond "06 before 07" (for the hardcoded exponents) and "09/14 before nothing" (their outputs aren't reused elsewhere). Re-running any of them reproduces its plots in `plots/<figX>/` byte-for-byte, with the caveats below.

This holds whether `data/` is the full internal dataset or the anonymized Zenodo export — see [`data/README.md`](data/README.md) for the one notebook (`11`) with a minor caveat when running against the Zenodo export specifically.

### Things that legitimately differ between runs

A handful of plotting calls have inherent, harmless non-determinism (embedded timestamps, unseeded jitter/bootstrap in a few seaborn calls, Python's string-hash randomization affecting draw order in a couple of spots). If a re-run produces a pixel-different JPG/PDF in one of these spots, that's expected — see the "Known sources of harmless non-determinism" section in `CLAUDE.md` for the specific list and how to confirm it's not a real regression.

## Notebooks that need the (now dead) database

`00_metadata.ipynb` and `01_data.ipynb` query NET CHECK's PostgreSQL/PostGIS database (raw GPS pings, aggregation tables, an imported OpenStreetMap extract for Germany — see [`sql/`](sql/) for the schema-setup queries) and write their results to `data/metadata` and `data/fig1`–`data/fig6`. That database no longer exists, so these two notebooks can only ever be read for reference now, not re-executed from scratch. The data they already produced is what every other notebook (and the Zenodo deposit) is built on.

| script(s) | what it did | wrote to |
|---|---|---|
| [`sql/`](sql/) | one-time setup: import the OSM Germany extract and derive tile/grid lookup tables used by the co-location queries | PostgreSQL database |
| [`00_metadata.ipynb`](00_metadata.ipynb) | panel size/activity metadata, stadium/event/fanzone metadata | `data/metadata` |
| [`01_data.ipynb`](01_data.ipynb) | co-location contact detection, at several spatial/temporal resolutions, plus OSM/home-work settings mapping | `data/fig1`–`data/fig6` |

Database tables these scripts queried (for provenance/reference only):

| table | content |
|-------|---------|
| `ex_corona_sdkv6` | raw mobile phone GPS samples |
| `covid_dids_pings_per_day_sdkv6` | aggregated daily counts of device IDs and pings per area and home location |
| `covid_network_sdkv6_tl[3,6,7,8]_[10,60]m` | precomputed co-location pairs at each spatial tile size (`tl3`/`tl6`/`tl7`/`tl8`) and time window (`10`/`60` min) |
| `covid_results_sdkv6` | daily panel data for Germany: active device IDs and sample rates per location and day |
| `home_work_sdkv6` | home/work location assignments per device ID |
| `ts_plz_population` | ZIP code to city/population mapping |
| `cluster_search_areas_v2` | stadium metadata |
| `planet_osm_polygon`, `planet_osm_line`, `planet_osm_point` | OpenStreetMap geometries (Germany extract) |
| `tuberlin_euro2024_tileid`, `tuberlin_euro2024_contour`, `tuberlin_euro2024_osm`, `tuberlin_euro2024_osm2`, `tuberlin_euro2024_tile2osmid` | tile/grid ↔ OSM feature lookup tables (built by `sql/`) |
| `euro2024_poi_all_smallestpolygon_cities` | OSM points of interest matched to their smallest enclosing polygon, by city |
| `txc_dt_grid_1000m` | 1 km grid used for spatial aggregation |

## Publishing data (notebook 15)

[`15_data_zenodo.ipynb`](15_data_zenodo.ipynb) reads the already-produced files in `data/` and writes the anonymized public release to `data_zenodo/`: hashing device IDs and dropping a few internal columns where privacy requires it, and copying files verbatim where it doesn't (metadata, aggregate contact counts, example geopackages — none of these contain device-level or personally identifiable data). It has no database dependency and is fully re-executable. `data_zenodo/`'s contents are what actually get uploaded to Zenodo, under the name `data/`.

## Repo layout

| path | contents |
|---|---|
| `common.py` | shared plot style + date-range helper used by most notebooks (see `CLAUDE.md`) |
| `sql/` | one-time DB setup queries (OSM import, tile/grid lookups) — historical reference only |
| `00_metadata.ipynb`, `01_data.ipynb` | data extraction from the (now dead) database |
| `02`–`14_*.ipynb` | figures and tables for the paper (see table above) |
| `15_data_zenodo.ipynb` | builds the public Zenodo data release from `data/` (not tracked in this public repo) |
| `data/` | pre-processed data consumed by notebooks 02–15 (not tracked in this public repo — see Zenodo) |
| `data_zenodo/` | the public subset of `data/` actually deposited on Zenodo (not tracked in this public repo — get it from Zenodo instead) |
| `plots/` | every notebook's output figures, one subfolder per figure (`fig1`, `figs1`, `fig2`, ...) |
| `figures/` | manuscript-ready assembled figure files; the `.jpg`/`.pdf` are tracked, the editable Inkscape `.svg` sources are not |
| `draft/` | manuscript source (not tracked in this public repo) |
| `notebooks/` | the author's personal scratch/exploration notebooks — not part of the reproducibility pipeline, not tracked in this public repo |

## Code and data availability

Scripts and data to reproduce all figures and results in the manuscript are deposited on GitHub ([github.com/st-sch/nc-euro24](https://github.com/st-sch/nc-euro24)) and Zenodo ([10.5281/zenodo.19726145](https://doi.org/10.5281/zenodo.19726145)).

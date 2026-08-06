Download the dataset from the [Zenodo deposit](https://doi.org/10.5281/zenodo.19726145)
and unzip it here, so that its contents (`metadata/`, `fig1/`, `fig3/`, `fig4/`, `fig5/`,
`fig6/`, `figs1/`) sit directly inside this `data/` folder — e.g. `data/metadata/panel_data.csv`,
not `data/data/metadata/panel_data.csv`.

## What's in it

This is an anonymized export of the full dataset used to produce the paper: device IDs
are one-way hashed, and a handful of internal bookkeeping columns (spatial/temporal tile
IDs, raw ping coordinates on already-aggregated contact records) are dropped. It's built
from the full dataset by [`15_data_zenodo.ipynb`](../15_data_zenodo.ipynb) — see that
notebook, or `CLAUDE.md`'s "Data files" section, for exactly what's redacted from which
file and why it doesn't affect any downstream analysis.

## What you can reproduce with it

Notebooks `02`–`14` all read only from this folder (or need no data at all) and reproduce
every figure and table in the paper byte-for-byte from this anonymized export — the
redacted columns are either unused by these notebooks, or used only for grouping/joining,
which hashing doesn't affect.

The one exception is [`11_figs8.ipynb`](../11_figs8.ipynb): four inspection cells (each a
bare `set(...).tl)` lookup) use a tile-ID column that's dropped from this export. They'll
raise an `AttributeError` if you run them — that's expected, not a bug. They only
document how the original author found the specific tile ID hardcoded a few cells later
(`tile_c = ...`); the notebook's actual saved output doesn't depend on re-running them, so
just skip past the error and continue.

`00_metadata.ipynb` and `01_data.ipynb` query the database that produced this dataset in
the first place; that database no longer exists, so those two notebooks can't be
re-executed from scratch by anyone, including the original authors. Start at `02`.

## Getting the unredacted data

The full, unredacted dataset (real device IDs, all internal columns) that generated this
export is not published, since it contains device identifiers that shouldn't be made
public. If you need it for verification beyond what's reproducible from the Zenodo
export, contact the authors.

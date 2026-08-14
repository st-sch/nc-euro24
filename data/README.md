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

The other is [`12_figs10.ipynb`](../12_figs10.ipynb) (Fig S10's example heatmap): it picks
25 illustrative device pairs per category with `random.seed(1); random.sample(sorted(x), ...)`,
sorted on the `pair` column. Since this export's device-pair identifiers are hashed
differently than the internal pipeline's, that sort order — and so which 25 real pairs get
shown — differs from a run against the internal dataset. This doesn't run into any error,
and the figure's actual point is unaffected: "random" pairs are co-located on exactly 1 day
out of the period by definition, and only "recurrent" pairs with ≥30 days of co-location are
eligible to be sampled, so whichever pairs get picked, the recurrent rows will always look
dense and the random rows sparse. It just means this particular figure isn't reproducible
byte-for-byte from this export, unlike everything else in `02`–`14`.

`00_metadata.ipynb` and `01_data.ipynb` query the database that produced this dataset in
the first place; that database no longer exists, so those two notebooks can't be
re-executed from scratch by anyone, including the original authors. Start at `02`.

## Getting the unredacted data

The full, unredacted dataset (real device IDs, all internal columns) that generated this
export is not published, since it contains device identifiers that shouldn't be made
public. If you need it for verification beyond what's reproducible from the Zenodo
export, contact the authors.

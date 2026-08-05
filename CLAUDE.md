# nc-euro24

## What this is

Analysis code for a paper on mass gathering events (MGEs — football matches,
concerts, festivals) and infectious-disease-relevant contacts, based on
anonymized GPS location data from ~350k mobile phone users in Germany,
April–August 2024. Paper draft: [`draft/main.tex`](draft/main.tex) (main
text) and [`draft/si.tex`](draft/si.tex) (SI). Read these for scientific
context before touching analysis code — variable/column names in the
notebooks often map directly to symbols in the paper (e.g. `c_{w,t}^i`).

Current task: readability cleanup of the notebooks (structure, naming, dead
code, duplication) with **zero change to any output** (plots, tables, saved
data). This is not a rewrite — it's a cleanup.

## Hard rules

- **Never read or modify `data/`, `data_zenodo/`, or `figures/` contents.**
  These are off-limits for context (too large / not meant for the assistant
  to inspect), even though notebooks read from and write to them.
- **Outputs must not change.** Every plot in `plots/`, every table (markdown
  tables embedded in notebook cells, files under `data/*` written by
  notebooks), and every printed number must be identical before/after a
  cleanup pass. Renaming a variable is fine; changing a computation,
  parameter, filter, or rounding is not — even if it looks like a bug fix.
  Suspected bugs go to the user as a question, never a silent fix.
- **Don't touch `notebooks/`** — this is the author's gitignored scratch
  archive of exploratory work, not part of the paper's reproducibility
  pipeline.
- **`data.zip` stays untracked** (already gitignored). Never `git add -A`;
  stage files explicitly.
- Don't restructure which notebook produces which figure/table, don't rename
  notebook files, don't change the `data/`→`plots/` directory layout. The
  pipeline shape stays; only the code inside each notebook gets cleaner.
- All cleanup work happens on the `cleanup/notebook-readability` branch, one
  notebook at a time, never directly on `main`.

## Repo map

| path | contents |
|---|---|
| `sql/` | queries against NET CHECK's PostgreSQL/PostGIS DB (raw GPS pings, OSM Germany extract) |
| `00_metadata.ipynb` | panel metadata, stadium/event/fanzone metadata → `data/metadata` (needs live DB) |
| `01_data.ipynb` | core contact-detection queries feeding figs 1–6 → `data/fig*` (needs live DB) |
| `02_figs1.ipynb` | Fig S1 |
| `03_fig1_figs3_figs4.ipynb` | Fig 1, S3, S4 (host-city contact rate time series) |
| `04_tabs2_tabs3.ipynb` | Table S2, S3 (sensitivity stats) |
| `05_figs5.ipynb`, `06_figs5_tabs4.ipynb` | Fig S5, Table S4 (scaling model) |
| `07_fig2_figs6_tabs8.ipynb` | Fig 2, S6, Table S8 (contacts per MGE type) |
| `08_fig3_tabs7.ipynb` | Fig 3, Table S7 (hourly contacts around matches) |
| `09_fig4_figs9_tabs8.ipynb` | Fig 4, S9, Table S8 (contact setting clustering, host cities) |
| `10_figs7_tabs7.ipynb` | Fig S7, Table S7 |
| `11_figs8.ipynb` | Fig S8 (OSM reverse-geocoding illustration) |
| `12_figs10.ipynb` | Fig S10 (recurrent vs. random contact schematic) |
| `13_fig5_figs11_tabs9_tabs10.ipynb` | Fig 5, S11, Table S9, S10 (small-worldness) |
| `14_fig6_figs12_figs13.ipynb` | Fig 6, S12, S13 (nationwide POI clustering) |
| `15_data_zenodo.ipynb` | exports data for the Zenodo deposit (gitignored, needs live DB) |
| `plots/`, `data/`, `data_zenodo/`, `figures/` | outputs — do not touch contents |

This mapping was reconstructed from filenames + notebook section headers;
the checked-in `README.md` predates the current file-numbering scheme and is
out of date — updating it is in scope, but only to correct facts, not to
change the structure it describes.

## Environment

- `.venv` has `jupyter`/`nbconvert` installed (`requirements.txt`).
- **The live PostgreSQL DB no longer exists.** `00_metadata.ipynb` and
  `01_data.ipynb` query it in places and those specific query cells can
  never be re-executed again, by anyone. `.env` still holds the (now-dead)
  `DB_USR`/`DB_PWD` vars; ignore them.
- `15_data_zenodo.ipynb` has **no DB dependency at all** — it only reads
  CSVs from `data/` and writes to `data_zenodo/`. Treat it exactly like
  02–14 for verification purposes (diff target is `data_zenodo/` instead
  of `plots/`).
- Notebooks 02–14 only read pre-processed CSVs/files already sitting in
  `data/` (written by 00/01 back when the DB existed) — fully
  re-executable, safe to verify by diffing outputs.

## Verifying a cleanup pass

For notebooks 02–14 and 15 (no DB dependency):

1. Before editing: note current outputs — plot file hashes in the relevant
   `plots/<figX>/` subfolder (or `data_zenodo/` for notebook 15), and any
   markdown tables / printed values in the notebook's existing cell outputs.
2. Clean up the code.
3. Re-execute the full notebook headlessly (`jupyter nbconvert --to
   notebook --execute ...` from `.venv`).
4. Diff: output files must be byte-identical (or pixel-identical if
   matplotlib metadata like timestamps sneaks in — check before assuming a
   mismatch is real), tables/printed numbers must match exactly. Diff via
   checksums (`md5sum`/`diff`), never by reading the data values themselves.
5. Report the diff result to the user; they commit manually after
   reviewing — don't `git commit` on their behalf.

**Known sources of harmless non-determinism** (confirmed by running the
same unmodified code twice and diffing): matplotlib's PDF backend embeds a
`/CreationDate` timestamp (a handful of bytes differ every run, PNG/JPG are
unaffected); `pydeck`'s `.to_html()` embeds a fresh random container `id`
(one line differs every run). Don't treat these as regressions — diff past
them (e.g. `diff` and manually confirm the only hunk is the date/id) rather
than requiring a full byte match for PDF/HTML outputs.

A subtler one: iterating `set(some_strings)` (e.g. `for city in
set(vac_data.city)`) draws overlapping semi-transparent `fill_between`
patches in an order that depends on Python's per-process string hash
randomization. This can shift a handful of antialiased edge pixels by a
few intensity levels (confirmed: re-running `03_fig1_figs3_figs4.ipynb`
unmodified twice gave two different JPG hashes for the same figure, one of
which matched a cleaned-up rerun exactly). If a JPG/PDF diff is tiny (a
handful of pixels, max channel delta in the single digits, confined to a
shaded region's edge) and you can't find a matching code difference,
suspect this before assuming a real regression — confirm by running the
pre-edit notebook (from git) twice and checking it also disagrees with
itself.

`statsmodels`' `model.summary()` also embeds a wall-clock `Date`/`Time`
line in its printed text — expect that one line to differ and check
everything else (coefficients, R², F-statistic, AIC/BIC...) matches
exactly instead.

`sns.stripplot(..., jitter=...)` (and similar dodge/jitter plotting calls)
draws each point at a randomly jittered x-offset using numpy's global
random state — if no seed was set earlier in that notebook, the point
cloud (and therefore the saved image) differs on every run, unmodified
code included. Confirmed for `08_fig3_tabs7.ipynb`: three independent runs
of the pre-edit notebook produced three different image hashes, with
differing pixels spread across the whole plot area (tens of thousands of
pixels, not a localized edge) — that spread pattern is the tell versus a
real regression. Same diagnostic as before: rerun the pre-edit notebook
(from git) a couple of times and confirm it disagrees with itself too.

The string-hash-order issue (see `set(vac_data.city)` above) also shows up
as `dict(zip(list(set(some_strings)), some_color_list))` — a common
idiom for building a category→color lookup. Confirmed in
`09_fig4_figs9_tabs8.ipynb`: a `cats_clus` inspection dataframe's `color`
column differed between runs because `cats` was a list of OSM key prefix
strings. Before treating this as a bug, check whether the resulting
mapping actually reaches a saved figure/table, or only an inert column in
a bare-display inspection cell — trace it downstream rather than assuming.
Also note: this same idiom is perfectly deterministic when `cats` holds
small integers instead of strings (CPython hashes small ints to
themselves, so `set()` order over them never varies) — same code shape,
different risk depending on the element type.

`sns.lineplot(...)` on *unaggregated* data also draws a bootstrapped
confidence-interval band by default (`errorbar=('ci', 95)`, no `errorbar=`
override) — another unseeded-randomness source, confirmed the same way in
`10_figs7_tabs7.ipynb` (three runs of the unmodified notebook, three
different image hashes for that one plot). Contrast with a `lineplot`/
`relplot(kind="line")` fed already-aggregated data (e.g.
`.groupby(...).mean().reset_index()` first) — no CI band to bootstrap,
fully deterministic. When a saved figure differs and the plotting call is
a seaborn line/strip/violin/swarm plot, check whether it's the
jitter-points or the CI-band case before assuming a regression.

**Always copy the current output file(s) to the scratchpad before the
first re-execution of a notebook**, not just a checksum. A checksum only
tells you *that* something changed, not *what* — and the original is
gone the moment nbconvert overwrites it. If a diff ever looks suspicious,
having the real old file (or the ability to regenerate it by checking out
the pre-edit notebook from git and running that) is what makes the
non-determinism call above possible instead of a guess.

**Also copy the notebook file itself to the scratchpad before editing it**,
not just its plot outputs. Many notebooks' cell outputs *are* the table
data for the paper's tables (markdown tables, printed p-values, etc. —
see e.g. `04_tabs2_tabs3.ipynb`), so the pre-edit `.ipynb` is itself a
ground-truth artifact to diff cell outputs against, the same way a
pre-edit plot file is.

For `00_metadata.ipynb` and `01_data.ipynb` (DB partially gone):

Both notebooks are structured in repeating segments: **DB query → save to
`data/...` → (often) immediately reload that same file from disk → further
pandas processing → save again**. Only the first part of each segment (from
the query up to and including its first save-to-disk) is unexecutable and
unverifiable now. Everything from the next local reload onward depends only
on the CSV already on disk, and is testable exactly like notebooks 02–14.

- Per section, find where the DB-query cell's result first gets written to
  `data/...`. Treat that cell and everything upstream of it (query
  construction, connection setup, any Python transform applied to the query
  result before the save) as **minimal-cleanup-only**: renaming, formatting,
  comments, obvious dead-code removal — nothing that reorders logic,
  changes a filter/parameter, or otherwise risks altering what gets sent to
  or returned from the DB. No execution possible here, so keep it
  conservative and ask if a change feels like more than cosmetic.
- Everything from the first subsequent `read_csv`/`read_pickle` of that same
  checkpoint onward: clean up normally and verify by the standard
  re-execute-and-diff method (starting execution from that reload point is
  fine — no need to re-run the DB cell above it).
- Pure Python literals with no DB dependency (hardcoded stadium-capacity
  dict, match schedule, fanzone list) and markdown/comments can be cleaned
  up freely regardless of position — safe by inspection.
- When in doubt whether a cell is still inside a DB segment, ask rather
  than guess.
- Do these two last, and flag anything borderline instead of proceeding.

## Before handing a notebook off for commit

- **Every code cell gets a one-line leading `#` comment** stating what it
  does, if it doesn't already start with one. Markdown section headers
  don't substitute for this — it's per-cell, not per-section.
- **Clear stored cell outputs** (`jupyter nbconvert --clear-output
  --inplace <notebook>`) before the user commits, for any notebook that's
  fully reproducible from `data/` (02–14, 15) — a reader can always rerun
  it to see results again, and clean diffs are worth more than stale
  embedded output.
- **Exception: `00_metadata.ipynb` and `01_data.ipynb`.** Their DB-derived
  cell outputs can never be regenerated (the DB is dead) — clearing them
  would permanently destroy information. Do not clear outputs there without
  explicitly checking with the user first when we get to those notebooks.
- Do this as the last step, after verification is already done — it's a
  metadata-only change (comments, stored outputs) that can't affect
  computed results, so it doesn't need its own re-execute-and-diff pass,
  just a quick re-run to confirm nothing broke syntactically before
  clearing.

## Table cells: standardize on print-to-markdown

Some notebooks (04, 06) already follow the pattern: compute a dataframe →
bare display for inspection → a dedicated `print(df.to_markdown())` cell →
a markdown cell right after with that exact text pasted in (this is what
becomes a paper table, e.g. Table S2/S4). Other notebooks (07) had a table
sitting only as a bare dataframe display, with no markdown/paste step.

Check every remaining notebook for this and add the `print(...to_markdown())`
+ pasted-markdown-cell pair proactively wherever a notebook's filename
implies it produces a table (`tabsN` in the name) but doesn't yet have one
in this form — don't wait to be asked per-notebook. Insert right after the
existing inspection cell, execute, capture the exact printed text, paste it
into a new markdown cell, then re-verify (the dataframe's own diff already
covers correctness; this step just needs the printed text and the pasted
cell to match character-for-character).

## Cleanup conventions

- Descriptive names over terse ones (`week_start`/`week_end` not
  `weeki`/`weekf`), *except* where a short name mirrors paper notation
  explicitly (keep a comment linking it to the symbol, e.g. `c_wt  # c_{w,t}^i in paper`).
- A small shared helper module (e.g. `common.py`) may hold the two things
  that are duplicated near-verbatim across most of notebooks 02–14: the
  matplotlib/seaborn style setup block, and the year/week → date-range
  construction block. Nothing else goes in it — no query helpers, no
  plotting functions, no data-loading logic. Each notebook stays otherwise
  self-contained.
- Remove dead/commented-out code and unused variables, unless a comment
  indicates it documents an intentional alternative (ask if unclear).
- No behavior changes disguised as cleanup: same filters, same rounding,
  same random seeds, same column selection.
- One notebook per commit; the user commits manually after reviewing the
  diff and the verification result — don't commit on their behalf.

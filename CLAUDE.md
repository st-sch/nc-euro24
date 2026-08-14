# nc-euro24

## What this is

Analysis code for a paper on mass gathering events (MGEs — football matches,
concerts, festivals) and infectious-disease-relevant contacts, based on
anonymized GPS location data from ~350k mobile phone users in Germany,
April–August 2024. Paper draft: [`draft/main.tex`](draft/main.tex) (main
text) and [`draft/si.tex`](draft/si.tex) (SI). Read these for scientific
context before touching analysis code — variable/column names in the
notebooks often map directly to symbols in the paper (e.g. `c_{w,t}^i`).

Initial task (now complete): readability cleanup of every notebook (`00`
through `15`) — structure, naming, dead code, duplication — with **zero
change to any output** (plots, tables, saved data). Each notebook was
cleaned, re-executed, diffed against its pre-edit outputs (accounting for
the documented non-determinism sources below), and committed one at a
time on the `1-cleanup` branch.

Work since then has moved to direct, user-requested changes rather than
pure cleanup: preparing the Zenodo data submission (`zenodo/data.zip`,
folder rename, umlaut-safe filenames), and analysis/figure work driven by
collaborator feedback on the manuscript draft (the contact-duration
analysis added to `13`, the ratio column added to Fig 2, the Fig 4/Fig 6
style harmonization). These changes deliberately *do* alter outputs — that
is the point of the request — but the same underlying discipline still
applies: implement exactly what was asked (nothing extra slipped in),
verify what actually changed after every edit (which cells, which files,
confirmed via diff — not assumed), and flag anything surprising (a bug,
an unexpected side effect, documentation that's gone stale) as a question
rather than resolving it silently. Several such things have gotten their own
named section below once confirmed and acted on: see "Corrected: Germany-wide
`contacts_unique`...", "Corrected: Fig 5 panel B / Fig S11's \"stacked\"
histograms weren't actually stacked", "Corrected: table numbering in
filenames vs. the manuscript", and "Corrected: Fig S7 panel B (DoKomi) plot
files were missing from `plots/`" (genuine bugs/mismatches, each fixed only
after explicit user sign-off) and "Known issue: \"day − 7\" baseline..." (a
methodological quirk, flagged and locally worked around, but not silently
fixed anywhere else) for the pattern to follow if this happens again.

## Hard rules

- **Never read or modify `data/`, `zenodo/data/`, or `figures/` contents.**
  These are off-limits for context (too large / not meant for the assistant
  to inspect) — `data/` and `zenodo/data/` are read from and written to by
  notebooks; `figures/` isn't touched by any notebook at all (it's the
  manuscript's manually-assembled final figures, `.jpg`/`.pdf` tracked,
  Inkscape `.svg` sources not) but is off-limits for the same reason.
  Listing a directory (filenames only, e.g. `ls data/metadata/`) is fine
  and used throughout this file — the line is about not opening a file and
  reading the values inside it.
- **Outputs must not change.** Every plot in `plots/`, every table (markdown
  tables embedded in notebook cells, files under `data/*` written by
  notebooks), and every printed number must be identical before/after a
  cleanup pass. Renaming a variable is fine; changing a computation,
  parameter, filter, or rounding is not — even if it looks like a bug fix.
  Suspected bugs go to the user as a question, never a silent fix.
- **Don't touch `notebooks/`** — this is the author's gitignored scratch
  archive of exploratory work, not part of the paper's reproducibility
  pipeline.
- **`zenodo/` stays untracked** (gitignored) — it holds the public data
  export (`zenodo/data/`) and the zip built from it (`zenodo/data.zip`).
  Never `git add -A`; stage files explicitly.
- Don't restructure which notebook produces which figure/table, don't rename
  notebook files, don't change the `data/`→`plots/` directory layout. The
  pipeline shape stays; only the code inside each notebook gets cleaner.
- All cleanup work happens on the `1-cleanup` branch, one notebook at a
  time, never directly on `main`.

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
| `07_fig2_figs6.ipynb` | Fig 2, S6 (contacts per MGE type; no numbered table — see "Corrected: table numbering..." below) |
| `08_fig3_tabs8.ipynb` | Fig 3, Table S8 (hourly contacts around matches) |
| `09_fig4_figs9_tabs9.ipynb` | Fig 4, S9, Table S9 (contact setting clustering, host cities) |
| `10_figs7_tabs8.ipynb` | Fig S7, Table S8 (shared with `08`) |
| `11_figs8.ipynb` | Fig S8 (OSM reverse-geocoding illustration) |
| `12_figs10.ipynb` | Fig S10 (recurrent vs. random contact schematic) |
| `13_fig5_figs11_tabs10_tabs11_tabs12.ipynb` | Fig 5, S11, Table S10, S11, S12 (small-worldness; S12 is the duration by-bin shape test) |
| `14_fig6_figs12_figs13_tabs13.ipynb` | Fig 6, S12, S13, Table S13 (nationwide POI clustering) |
| `15_data_zenodo.ipynb` | exports data for the Zenodo deposit → `zenodo/data/` (gitignored; no DB dependency, see "Environment" below) |
| `plots/`, `data/`, `zenodo/data/`, `figures/` | outputs — do not touch contents |

This mapping was reconstructed from filenames + notebook section headers.
`README.md` has since been rewritten to match and is kept in sync as
notebooks change.

## Corrected: table numbering in filenames vs. the manuscript

Notebook filenames encode which figure/table they produce (e.g. `tabs8` =
"this notebook produces Table S8"), and this file treats that as ground
truth. This used to be wrong for several notebooks — a first pass (kept
deliberately undocumented-as-fixed for a while, per the user's earlier
call, so the mismatch would get reconciled deliberately rather than baked
silently into anyone's mental model) found a likely off-by-one starting at
S7, based on comparing table *captions* in `draft/si.tex` to the filenames.
That first pass turned out to have two errors of its own, both caught only
once the notebooks' actual pasted-markdown-table *content* (not just
captions) was matched against `draft/si.tex`'s actual data values line by
line:

- **`13_fig5_figs11_tabs9_tabs10.ipynb`**: the first pass assumed the
  positional pairing "filename S9,S10 → actual S10,S11" (i.e. home-to-home
  distance = S10, contact count = S11). Matching actual printed p-values
  against `si.tex` showed the opposite: `tab:s10`'s data (`10 cities,
  recurrent: KS=0.86, U=0.57`) exactly matches the notebook's contact-*count*
  test, and `tab:s11`'s data (`KS=4.4e-10, U=0.96`) exactly matches the
  home-to-home-*distance* test. So the real mapping is distance → **S11**,
  count → **S10 (unchanged)** — the reverse of the first pass's guess.
- **`07_fig2_figs6_tabs8.ipynb`**: the first pass assumed this notebook's
  "Table S8"-labeled cell (`to_plot2`, a per-event contact-rate reference
  table) was actually Table S7 ("Notable news articles on MGE" — the
  rainfall/riot bullet list). It isn't: that cell is explicitly commented
  "not itself a numbered table in the paper," and Table S7's actual content
  (confirmed with the user) is manually researched from news coverage, not
  computed from any contact data — no notebook produces it. `07` doesn't
  correspond to any numbered SI table at all.

The other three were confirmed correct by the same value-matching method:
`08`/`10` jointly feed Table S8 (hourly p-value tables, football + concert
columns), `09` produces Table S9 (cluster/map-feature weights — matched
row-for-row, e.g. `amenity:bench=1904`), and `14` produces Table S12
(matched the same way, e.g. `amenity:bench=1002`) — `14` just never had a
`tabsN` filename suffix at all despite producing a real table.

Fixed by renaming notebooks and relabeling their internal "Table SN"
comments/variable names to match:

| old filename | new filename | table(s) |
|---|---|---|
| `07_fig2_figs6_tabs8.ipynb` | `07_fig2_figs6.ipynb` | none (see above) |
| `08_fig3_tabs7.ipynb` | `08_fig3_tabs8.ipynb` | S8 |
| `09_fig4_figs9_tabs8.ipynb` | `09_fig4_figs9_tabs9.ipynb` | S9 |
| `10_figs7_tabs7.ipynb` | `10_figs7_tabs8.ipynb` | S8 (shared with `08`) |
| `13_fig5_figs11_tabs9_tabs10.ipynb` | `13_fig5_figs11_tabs10_tabs11.ipynb` | S10 (count), S11 (distance) — filename kept in ascending order rather than the notebook's internal cell order |
| `14_fig6_figs12_figs13.ipynb` | `14_fig6_figs12_figs13_tabs12.ipynb` | S12 |

Takeaway for next time: when reconciling a notebook against a manuscript
table, match actual data values, not just captions or thematic similarity
— both of this pass's errors were caused by trusting a plausible-sounding
correspondence instead of checking numbers.

**Follow-up shift, separate from the fix above:** shortly after this fix,
`13`'s contact-duration analysis gained an actual numbered table of its own
(a by-bin duration shape test, chosen over an omnibus alternative that was
tried first and kept as unlabeled supplementary code once the by-bin
version proved more informative) and was given the next available number,
**S12**. Since manuscript table numbers are assigned by physical order of
appearance, not by `\label{tab:sN}` name, inserting a new table before the
existing Table S12 (`14`'s map-feature-weights table) pushes it to **S13**
— so `14_fig6_figs12_figs13_tabs12.ipynb` was renamed again to
`14_fig6_figs12_figs13_tabs13.ipynb`. This repo's notebooks/docs reflect
S12→`13`, S13→`14` throughout; `draft/si.tex` itself was deliberately left
untouched (the user is reconciling it separately, outside this repo).

## Corrected: Germany-wide `contacts_unique` was double-counting same-day pairs

`01_data.ipynb`'s Germany-scope "unique pairs" count (feeding
`ncontacts_germany_{cdef}.csv` and, downstream, `sensitivity_germany.csv`)
used to dedupe only on `tl{n}`/`stime`, not `lon`/`lat`. Since the raw
ping coordinates aren't tile-quantized, a device pair meeting more than
once on the same day, at slightly different exact coordinates within the
same tile, was counted as multiple "unique" pairs instead of one. The
host-city version of the same computation already dropped `lon`/`lat`
(and matched its own on-disk ground truth) — only the Germany-wide version
had drifted. Fixed by adding `lon`,`lat` to the drop list in both Germany
cells (mirroring the host-city ones); `data/fig1/ncontacts_germany_*.csv`
(all 5 resolutions) and `sensitivity_germany.csv` were regenerated for
real from the already-on-disk `colocations_germany_*.csv` files (no DB
needed), and the `data_zenodo/` mirrors refreshed to match.

Net effect on Germany-wide `contacts_unique`: **~34% lower** (fairly
uniform across days/resolutions, not concentrated on event or non-event
days specifically). Host-city and host-venue numbers are untouched — this
was a Germany-only bug.

Regenerated as a result: **Fig S4** (`03_fig1_figs3_figs4.ipynb`, Germany
section), the Germany half of **Table S3** (`04_tabs2_tabs3.ipynb`,
markdown cells pasted after cell 20/24), and the Germany column of **Fig 2
and Fig S6** (`07_fig2_figs6.ipynb`, plus its underlying
non-numbered reference table pasted after cell 16). None of these changed
qualitatively — same event-day peaks/dips in Fig S4 (correlation ≈0.95 to
the old detrended series), no significance flips in Table S3 (all
p-values stayed comfortably >0.05 in both the main test and the
non-MGE-vs-non-MGE null check, at every resolution), and identical row
order with only the Germany dot column shifting left in Fig 2/S6 (~34%
lower, ~0.96 correlation to the old values). **Not** touched, because
they never read Germany-wide `contacts_unique`: Table S2 (host cities
only), Table S4/`06_figs5_tabs4.ipynb` (city/stadium regression only, no
Germany term), and the real Table S8 (`08`/`10`'s hourly p-value tables —
built from `data/fig3/contacts_cities_stadiums.csv`, not
`ncontacts_germany_*`).

## Corrected: Fig 5 panel B / Fig S11's "stacked" histograms weren't actually stacked

`13_fig5_figs11_tabs10_tabs11_tabs12.ipynb`'s Fig 5 panel B and Fig S11 (home-to-home
distance, recurrent vs. random, event vs. non-event —
`plots/fig5/stable_random_homehomedist_germany_linear.{jpg,pdf}` and
`plots/figs11/stable_random_homehomedist_city_linear.{jpg,pdf}`) have used
`sns.FacetGrid(..., hue="stability").map(sns.histplot, ..., multiple="stack",
...)` since the original readability-cleanup commit (`9dc86aa`) — i.e. this
predates all of this session's collaborator-feedback work, and had
presumably been part of the reviewed/published figures the whole time.
`FacetGrid.map()` (unlike `map_dataframe()`) calls the plotted function once
per hue level, passing only that level's subset each time, so
`multiple="stack"` had no second category to stack against and was silently
a no-op. What actually rendered was two independent, alpha-blended
(`alpha=0.75`) bars per bin, not a true stack — confirmed by inspecting the
rendered `Rectangle` patches directly (both categories' bars started at
`y0=0` in the same bin, instead of one starting where the other's top ends).
The visible top of the taller bar in each bin reflected `max(random,
recurrent)`, not their sum.

Found while adding a new duration-count stacked histogram this session:
`multiple="stack"` and `multiple="dodge"` produced byte-identical output on
that new cell — the tell that neither was doing anything — and tracing why
led straight back to this same pre-existing pattern in Fig 5B/S11, unrelated
to anything changed this session. Grepped the rest of the repo for
`multiple=` afterward — no other notebook uses this seaborn parameter, so
the bug is isolated to these two figures (plus the also-affected, never-yet-
committed new duration cells, fixed at the same time).

Fixed, with explicit user sign-off, by switching to `grid.map_dataframe()`
with a single `sns.histplot(data=data, ..., hue='stability', ...,
multiple='stack', legend=False)` call per facet (so both categories are seen
together and stacking is real), plus a manually-built legend since hue is no
longer set on the `FacetGrid` itself. Verified post-fix: bar patches are now
correctly cumulative (bottom category's top edge == top category's bottom
edge). Net effect: bar heights in Fig 5B/S11 changed — same qualitative
story (recurrent contacts cluster at short home-to-home distances, random
contacts at long distances, on both event and non-event days), but
different absolute bar heights in the overlap region between categories
than the pre-fix version.

## Corrected: Fig S7 panel B (DoKomi) plot files were missing from `plots/`

Found while running a full reproducibility test of notebooks 02–14 against a
real Zenodo download (`data/` swapped out for the public export, `data_ref/`
holding a backup of the original for comparison). `10_figs7_tabs8.ipynb`
produces Fig S7 from whichever event `event_here` is currently set to (the
cell is a manual swap: `event_here, event_hour = 'Rammstein', 19` is active,
`'DoKomi', 10` sits commented out right below it) — so a single execution
only regenerates one of the figure's two panels. Only the Rammstein branch's
output (`plots/figs7/contacts_around_Rammstein_*`) was git-tracked; there was
no `plots/figs7/contacts_around_DoKomi_*` at all. Tracing git history found
why: `plots/figs3/contacts_around_DoKomi_*` existed once, but got deleted by
commit `6cc6a1c` ("matched folders for plots with figure numbering") as part
of a `figs3`→`figs7` path reorg — the Rammstein files reappeared under the
new `plots/figs7/` path in that same reorg, but the DoKomi files never did,
and nobody re-ran the DoKomi branch afterward to regenerate them.

Confirmed this was a lost artifact, not a broken computation: temporarily
swapped `event_here` to `'DoKomi', 10`, re-ran, and pixel-diffed the result
against the pre-reorg committed version (`6cc6a1c^`) — same image dimensions,
differing only by the jitter/CI-band non-determinism already catalogued for
this notebook's violin/line plots. Fixed by regenerating and committing the
6 missing files (`contacts_around_DoKomi_sumtooneFalse{,_line,_simple}.{jpg,pdf}`)
under `plots/figs7/`; `10_figs7_tabs8.ipynb` itself is unchanged (still
defaults to the Rammstein branch, matching its Table S8 markdown cell).

Takeaway for next time: this notebook's Rammstein/DoKomi split is a
single-variable branch, not a pair of sibling cells like the ones catalogued
in "Notebook structure" below — re-executing it only ever regenerates
*one* of Fig S7's two panels. Verifying or regenerating this notebook's
output means running it twice, once per `event_here` value, or the other
branch's plots will silently go stale (as happened here).

## Known issue: "day − 7" baseline can collide with a different real MGE

Several notebooks (`03`, `07`, `08`, `13`) build a non-event baseline day by
shifting each MGE's day back 7 days (same weekday, no event — or so the
assumption goes). An in-stadium contact-duration comparison built (and
later removed, see below) in `13_fig5_figs11_tabs10_tabs11_tabs12.ipynb` surfaced a
real hole in that assumption: when MGEs cluster densely in the same city
within a week (a multi-night residency like Rammstein's 5 nights in
Gelsenkirchen, or back-to-back EURO 2024 matches), the shifted baseline day
can itself land on a *different* real MGE day. Concretely, for the
host-city event table: 34 of 190 baseline days (18%) collide with a
different real event this way — e.g. Gelsenkirchen's Aug 3 BLiga match's
baseline (July 27) is itself a Rammstein concert night. Confirmed at the
time: before filtering these out, ~19% of "in-stadium" pair-day instances
in that comparison were sitting on a supposedly non-event baseline day
that was actually a different concert night; after filtering, that
dropped to noise level (3 instances).

This is a property of the shared `day - 7` convention itself, not a bug
introduced by any one notebook — and it wasn't silently fixed anywhere.
The in-stadium comparison that surfaced this (which built its own filtered
`match_base_clean`, excluding any shifted day that coincides with a
different real MGE) was later removed from `13` entirely — it drew from
`data/fig3/contacts_cities_stadiums.csv`, the only place in the notebook
that touched a data source outside `data/fig5/follow_didpairs*.csv`, and
was dropped for that inconsistency once the rest of the contact-duration
analysis matured. The `match_base_clean` fix went with it. Nothing about
`03`, `07`, `08`'s existing outputs was ever touched by this — this stays
flagged here in case it's ever worth rechecking there too, per the "flag
as a question, never a silent fix" rule above.

## Nomenclature

Short names recur across notebooks with consistent meaning. Preferred
descriptive spellings are given where a notebook has already been cleaned
up to use them; older/uncleaned code may still use the short form.

| name | meaning |
|---|---|
| `cdef` | co-location resolution key, e.g. `'tl7_10m'` = ~16 m spatial tile (`tl7`) × 10-minute time window. Alternatives seen in sensitivity analyses: `tl5`≈62 m, `tl6`, `tl8`≈8 m, and a `_60m` time-window variant. Selects which precomputed `data/fig1/*_{cdef}.csv` file to load. |
| `period_start`, `period_end` (was `di`/`df`) | start/end date of the analysis period — 2024 calendar weeks 18–31, i.e. 2024-04-29 to 2024-08-04. Built by `common.week_range()`. |
| `ndids` | panel size: number of unique device IDs observed for a given scope (city/Germany/stadium). |
| `pdid` | population share of the panel: `ndids / population`. |
| `pdid_stad` | venue-level counterpart to `pdid`: `ndids_stad / capacity` (panel devices detected inside the stadium, as a share of stadium capacity). `ndids_stad` comes from `panelstad_data2.csv` merged on `day`/`area_id`. |
| `fpingsperdid` | ping frequency per device per day, as a *fraction of the day* (raw pings-per-device-per-day divided by 144, the number of 10-minute windows/day). Used as a sampling-activity covariate. A `_wo_inactive` variant excludes device-days with zero pings from the average (documents an alternative the author considered; both are usually computed, only one used). |
| `expo_city_p`, `expo_city_q`, `expo_stad_p`, `expo_stad_q` | OLS log-log regression exponents (contacts ~ `ndids`^p · `fpingsperdid`^q) fit separately for cities and stadiums in `06_figs5_tabs4.ipynb`, then hardcoded into `07_fig2_figs6.ipynb` to bias-correct contact rates before ranking MGEs. |
| `hour_rel` | hour relative to an event's start hour (`hour - hour_match`); 0 = the event's start hour. |
| `match_rel` | categorical label derived from `hour_rel`: `'before match'` / `'during match'` / `'after match'` (and sometimes `'day of the match'` for the full-day aggregate, usually computed but not plotted — see the commented-out concat line wherever you see it). |
| `event` (boolean column) | whether a row corresponds to an actual MGE occurrence (`True`) vs. a non-event baseline day (`False`) — baselines are usually the same weekday 7 days earlier, or a random non-event day matched on city/weekday. |
| `stability` / `randstab` | contact-recurrence classification: `0` = "random" (the device pair co-located on exactly one day over the whole period), `1` = "recurrent"/"stable" (co-located on ≥2 days). Computed once as `randstab` and merged onto other frames by `pair`. |
| `dhome1`, `dhome2` | contact-to-home distance for device 1 and 2 of a pair, sorted so `dhome1 <= dhome2` (device identity within a pair is otherwise arbitrary). |
| `dhometohome` | home-to-home distance between the two contact partners — the "small-world" / effective-travel-distance metric in Fig 5. |
| `pair` | either a device-pair identifier (string/hashed, small-worldness notebooks) or, after a `groupby(...).pair.apply(len)`-style aggregation, a *count of contacts* — same column name reused for both across the pipeline; check which stage of a notebook you're in. |
| `venue` | an OSM key:value pair identifying a contact setting/map feature, e.g. `'amenity:parking'`. A leading `*` (e.g. `'*amenity:bench'`) marks a feature derived from an OSM *point* (node) rather than a polygon/line geometry — this convention is used consistently for display labels, not in the raw data. |
| `to_cluster`, `to_cluster2`, `to_cluster3` | standard clustering-pipeline stage names, in order: raw pivoted (feature × condition) matrix → deviation-from-baseline matrix → z-score normalized matrix (via `sklearn.StandardScaler`) — the last of which feeds `sns.clustermap`. |
| `cats_clus` | dataframe mapping each clustered item (map feature) to its assigned cluster number, from `scipy.cluster.hierarchy.fcluster` cutting the clustermap's own linkage matrix at a fixed depth (`depth = 3` throughout). |
| column suffixes `_1`/`_2`/`_3` | scope, in the sense the paper uses "host venue / host city / Germany": `_1` = host city, `_2` = host venue/stadium, `_3` = Germany at-large. Not universal — always check the surrounding `rename(columns=...)` in the specific notebook. |
| `min_contacts` (was `ncthr`) | minimum contact-count threshold used to exclude sparse/unreliable rows before a regression or clustering step. |

## Methodology (notebook ↔ paper section map)

For anyone adding a new notebook against this same data: here's which
existing notebook implements which piece of the paper's Methods/SI, so you
can reuse the pattern instead of re-deriving it.

| method | paper section(s) | implemented in |
|---|---|---|
| Co-location contact definition (16 m / 10 min default) and sensitivity to alternative resolutions | Methods "Co-location contacts"; SI "Co-location contacts", "Spatio-temporal resolution", "Duration of contacts", "Counting contacts" | `01_data.ipynb` (extraction), `04_tabs2_tabs3.ipynb` (sensitivity significance tests) |
| Detrended host-city / Germany-wide contact rate time series (weekday- and holiday-adjusted baseline) | Methods "Contact rates in MGE host cities" | `03_fig1_figs3_figs4.ipynb` |
| Sampling-bias scaling correction: OLS on `log(ndids)`, `log(fpingsperdid)` | Methods "Contact rate comparison across MGEs and host cities"; SI "Comparability of contact exposures across MGEs" | `06_figs5_tabs4.ipynb` (fits exponents), `07_fig2_figs6.ipynb` (applies them to rank MGEs) |
| Hourly contact dynamics around a single event (before/during/after) | Methods "Spatio-temporal contact dynamics"; SI "Temporal distribution of MGE contacts" | `08_fig3_tabs8.ipynb` (EURO 2024, German matches), `10_figs7_tabs8.ipynb` (Rammstein/DoKomi) |
| Contact-setting reverse geocoding to OSM features | Methods "Contact settings from reverse geocoding"; SI "Identification of contact settings using OpenStreetMap" | `11_figs8.ipynb` (worked example), applied throughout `09`/`14` |
| Hierarchical clustering of settings by similarity of contact-dynamics profile (Pearson correlation matrix, Ward linkage, Euclidean metric, cut to 3 clusters) | SI "Identifying settings with similar contact dynamics" (host cities subsection → `09`; Germany at-large subsection → `14`) | `09_fig4_figs9_tabs9.ipynb` (host cities, EURO 2024 German matches), `14_fig6_figs12_figs13_tabs13.ipynb` (nationwide, ESP–GER semifinal) |
| Recurrent vs. random contact classification (co-located on ≥2 days vs. exactly 1) | SI "Recurrence of contacts", "Counting recurrent and random contacts" | `12_figs10.ipynb` (schematic), `13_fig5_figs11_tabs10_tabs11_tabs12.ipynb` (applied + tested) |
| Home-to-home ("small-world") distance | SI "Smallworldness of contacts" | `13_fig5_figs11_tabs10_tabs11_tabs12.ipynb` |

## Notebook structure: sibling main/extended figure cells

Several notebooks contain two (or more) near-duplicate plotting cells: a
"main text" version and an "extended"/SI version of the same plot, one
right after the other, differing mainly in which columns/series are
included, axis scaling, or scope (all cities vs. one city). When asked to
modify or extend *any* figure, check for a sibling cell first — the
fastest and safest path is usually to diff the two existing cells and port
the relevant bit across, not to build from scratch. Every cell in every
notebook already has a comment saying what it is (a real figure, an
unsaved exploratory variant, a sanity check, ...) from the cleanup pass —
read those first to find the siblings below quickly. Known instances,
notebook by notebook:

- **`03_fig1_figs3_figs4.ipynb`** — cities section: Fig 1 (`plots/fig1`)
  plots only 3 selected cities (Düsseldorf, Frankfurt, Stuttgart); the very
  next two cells run the identical plot for *all* cities, unique and
  non-unique contacts respectively (both unsaved/exploratory) — that's the
  template for "show more cities" or "show non-unique instead of unique".
  Fig S3 then combines unique+non-unique into one long-format plot. Germany
  section: a detrended and a non-detrended version of the same plot are
  each unsaved, then combined into the saved Fig S4 — template for adding a
  third baseline variant.
- **Fig 2 vs. Fig S6** (`07_fig2_figs6.ipynb`): both are `sns.PairGrid`
  dot plots with `y_vars=["event"]`. Fig 2 uses `x_vars=['ncontacts_1',
  'ncontacts_3']` (host city, Germany; linear axes, `titles_top = ['host
  city', 'Germany']`, `aspect=.1`), plus a third `x_vars` entry, `ratio`
  (host-city/Germany relative increase, its own `to_plot3` copy of
  `to_plot2` so the reference dataframe above stays untouched, its own
  `xlim`/`aspect=.15`/dashed reference line at 1, since it's a different
  unit from the other two — a collaborator-requested addition, in new
  cells right after the original 2-column version rather than replacing
  it). Fig S6 uses `x_vars=['ncontacts_2','ncontacts_1','ncontacts_3']` —
  host venue (`ncontacts_2`) added as the first column — with
  `ax.set_xscale('log')` per axis, different `xmin`/`xmax` padding
  (`.5x`/`1.5x` instead of `-5`/`+5`), `aspect=.15`, and a 3-element
  `titles`/`titles_top`. Adding a column to either is "copy the sibling's
  `x_vars`/`titles`/`titles_top`/loop body in"; decide there whether to
  also adopt S6's log scale, since it's presumably there because
  venue-level contacts span a much wider range.
- **Fig 4 vs. Fig S9** (`09_fig4_figs9_tabs9.ipynb`): Fig 4 panel A is the
  clustermap; Fig S9 is a per-feature (not per-cluster-aggregate) barplot
  breakdown — a finer-grained sibling rather than a column-superset one,
  but same "check the SI version first" logic applies. Fig 4 panel A's
  clustermap is also now a style sibling of **Fig 6 panel A**
  (`14_fig6_figs12_figs13_tabs13.ipynb`) rather than just a same-notebook one —
  both use the same "move the colorbar to a horizontal axes below the
  matrix" trick (Fig 4's version computes the position from
  `g.ax_heatmap.get_position()` rather than Fig 6's hardcoded figure
  fractions, since the two clustermaps have different `figsize`/
  `dendrogram_ratio`). Both also share the axis label `'contact setting'`
  (renamed from `'OSM map feature'` in both, plus Fig S9's x-axis) and the
  same red/green/blue `husl_palette(3)` cluster-color convention; Fig 4's
  three cluster labels are `'public venues & stadium'`, `'home & urban
  amenities'`, `'commuting'` (set once in `clcm2label`, propagates to
  panels B–D's titles and Fig S9's shaded-region labels), analogous to Fig
  6's `cl_labels = ['socializing', 'shopping', 'routine']`. If either
  clustermap's style changes again, check the other for whether it should
  follow.
- **Fig 3/S7 "_line"/"_simple" variants** (`08_fig3_tabs8.ipynb`,
  `10_figs7_tabs8.ipynb`): the saved-but-unused alternate visualizations
  (violin+stick, line plot) sitting next to the actual figure are earlier
  exploration, not siblings to extend from.
- **`13_fig5_figs11_tabs10_tabs11_tabs12.ipynb`** has the cleanest instance of this
  pattern in the repo: the entire "## 10 cities" section (Fig 5, Fig S11,
  Table S10/S11 rows) is repeated cell-for-cell in the "## 1 city" section
  right after it, with the only difference being a
  `dist_cmp[dist_cmp.city=='Gelsenkirchen']` filter. **Adding a third scope**
  (e.g. a different single city) means copying that whole section and
  swapping the filter — every cell's comment already says "(10 cities)" or
  "(Gelsenkirchen)" to make the parallel obvious. The same notebook also
  has a contact-duration analysis tacked onto the end of each scope's
  section: a plain event-vs-non-event duration histogram, a by-recurrence
  breakdown (reusing `dist_cmp`'s existing `dur`/`stability` columns,
  previously only used as scatter-dot size), an omnibus per-contact
  duration test (kept as unlabeled supplementary code, not a numbered
  table — see below), and **Table S12**, a by-duration-bin "shape" test.
  Motivation and reasoning behind this analysis (moved out of the notebook's
  markdown cells, since a reader just re-running the pipeline doesn't need
  it, but it's worth keeping somewhere): a collaborator asked whether
  MGE-related contacts are short or long, since that matters for
  transmission risk. The omnibus test confirmed durations run longer on
  event days overall, but its effect sizes turned out to be misleadingly
  dominated by sample size (see the effect-size discussion elsewhere in
  this history) and it couldn't address the collaborator's actual visual
  observation — that the *shape* of the random-contact duration
  distribution looks redistributed on event days (more mass in 20-100min,
  less in the shortest bin), not just uniformly shifted. Table S12 tests
  that shape question directly and was chosen for the paper over the
  omnibus version for exactly that reason. An earlier in-stadium-vs-host-city
  comparison (a different data source, `data/fig3/contacts_cities_stadiums.csv`)
  was later removed for being the only thing in the notebook not sourced
  from `data/fig5/follow_didpairs*.csv` — see "Known issue: baseline-day
  collisions" below for the methodological finding it surfaced before
  being dropped. The whole duration analysis was originally prototyped as
  a standalone notebook (`16_contact_duration.ipynb`, since deleted once
  folded in here) before the user decided it belonged in `13` instead —
  "even if the plot doesn't end up in the paper, we do the same
  elsewhere."
- **Fig 6 panel B and its combined-axes alternate**
  (`14_fig6_figs12_figs13_tabs13.ipynb`): same `changes`/`for_heatmap9` data, two
  different layouts — a 3-row stacked-subplot version (saved, one row per
  cluster) and a single combined-axes plot (unsaved alternate,
  `plt.savefig` calls commented out). These two swapped roles once already
  (the combined-axes version used to be the saved one) — if asked to swap
  again or to add a new cluster/row, edit whichever cell is currently
  saved and mirror the change into the other.
- **`06_figs5_tabs4.ipynb`** ("## for cities" vs "## for stadiums"): the
  same OLS-regression-and-scatter procedure run twice, once per scope, each
  producing its own Fig S5 panel and Table S4 exponents — template for
  adding a third scope (e.g. a fan-zone-level regression).

## Data files

Column lists below come from reading notebook *code* (what columns it
accesses/renames/merges on) — never from opening files under `data/`
directly, per the hard rule above. "Writer" = the notebook whose DB query
produces the file; "readers" = notebooks 02–15 that consume it. Treat this
as a map of what each notebook expects, not a verified schema dump.

| file | columns used in code | writer | readers |
|---|---|---|---|
| `data/metadata/panel_data.csv` | `city`, `ndids` | 00 | 06, 07, 15 |
| `data/metadata/panel_data_germany.csv` | `day`, `ndid_1`, `ndid_2`, `pdid_1`, `pdid_2` | 00 | 07, 15 |
| `data/metadata/stadium_data.csv` | `city`, `area_id`, `capacity`, `population` | 00 | 06, 07, 15 |
| `data/metadata/stadname_data.csv` | `area_id`, `area_name` | 00 | 15 only — the `aid2name`/`aid2city`-from-this-file code path was dead in 03/07/09 (removed in cleanup); `aid2city` there is built from a hardcoded dict instead |
| `data/metadata/data_pingfreq.csv` | `city`, `ndids` (renamed `ndids_wo_inactive`), `npings` | 00 | 06, 07, 15 |
| `data/metadata/panelstad_data2.csv` | `day`, `area_id`, `ndids` (becomes `ndids_stad` after merge) | 00 | 06, 07, 15 |
| `data/metadata/event_data.csv` | `day`, `city`, `area_id`, `match`, `is_football`, `capacity` | 00 | 01, 03, 06, 07, 08, 10, 13, 15 |
| `data/metadata/euro2024_match_data.csv` | `city`, `day`, `hour_match`, `match` | 00 | 01, 08, 15 |
| `data/metadata/vacation_data.csv` | `city`, `day_start`, `day_end` | 00 | 03, 07, 15 |
| `data/fig1/ncontacts_cities_{cdef}.csv` | `resolution`, `city`, `day`, `event`, `contacts_nonunique`, `contacts_nonunique_stadium`, `contacts_unique`, `contacts_unique_stadium` | 01 | 06, 07, 15 |
| `data/fig1/ncontacts_germany_{cdef}.csv` | same minus `city`/`event` | 01 | 03, 07, 15 |
| `data/fig1/colocations_{cities,germany}_{cdef}.csv` | `day`, `tl{n}`, `stime`, `dids_x`, `dids_y`, `in_stadium`, `city` (cities file only), `lon`, `lat` — raw co-location pairs, upstream of the `ncontacts_*` aggregates | 01 | 15 (hashes `dids_x`/`dids_y` for public release) |
| `data/fig1/sensitivity_cities.csv` | `resolution`, `city`, `day`, `event`, `contacts_nonunique`, `contacts_unique`, `to_baseline_nonunique`, `to_baseline_unique` | 01 | 04, 15 |
| `data/fig1/sensitivity_germany.csv` | same minus `city`/`event` | 01 | 04, 15 |
| `data/fig3/contacts_cities_stadiums.csv` | `city`, `day`, `stime`, `dids`/`pair`, `in_stadium`, `area_id` (`hour` derived from `stime`; `tl7`/`tt` present but unused by 08/10, dropped for public release) | 01 | 08, 10, 15 |
| `data/fig3/contacts_cities_stadiums_tmp.csv` | raw pre-pair form: `day`, `stime`, `tl7`, `dids`, `sources`, `lon`, `lat`, `in_stadium`, `area_id`, `city` | 01 (written, then immediately reloaded within the same notebook) | 15 |
| `data/fig4/contacts_matchdays_osmmapped.csv` | `city`, `germany`, `hour_rel`, plus arbitrary OSM attribute columns; `tl`/`tile_id` are explicitly excluded from 09's per-attribute loop (not otherwise used there) but **are** used by 11 (`.tl`, see below) | 01 | 09, 11, 15 |
| `data/fig4/contacts_matchdays_osmpointmapped2.csv` | `city`, `germany`, `hour_rel`, `osm_id_point`, `amenity_point`, `service_point`, `shop_point`, `tourism_point`; same `tl` caveat as `osmmapped.csv` | 01 | 09, 11, 15 |
| `data/fig4/contacts_matchdays_homework.csv` | `city`, `germany`, `hour_rel`, `is_home`, `is_work` (renamed `home`/`work` downstream); `tl`/`tile_id` excluded from 09's per-attribute loop, not otherwise used | 01 | 09, 15 |
| `data/fig4/contact_osm_map_osmid_*.gpkg` | geopackage of contact points/polygons for one illustrative tile (Fig S8 example) | 01 | 11, 15 |
| `data/fig5/follow_didpairs.csv` | `day`, `stime`, `pair` (`tl7` dropped by 01 already; `lon`/`lat`/`tt` present but unused by 13, dropped for public release) | 01 | 13, 15 |
| `data/fig5/follow_didpairs_cities.csv` | `day`, `city`, `stime`, `pair`, `area_id`, `dhome1`, `dhome2`, `dhometohome` (`lon`/`lat` present but unused by 13, dropped for public release) | 01 | 13, 15 |
| `data/fig6/poi_contacts2.csv` | `venue`, `day`, `stime`, `pair` (`hour` derived from `stime`; `venue_type`/`tt` present but not referenced by 14, dropped for public release) | 01 | 14, 15 |
| `data/fig6/poi_contacts3.csv` | polygon-inclusive alternative to `poi_contacts2.csv` — referenced only in a commented-out line in 01 and 14, effectively unused | 01 (commented out) | none |
| `data/fig6/fanzone0_contacts.csv` | `day`, `stime`, `dids`, `lon`, `lat`, `tl7`, `osm_id`, `name` | 01 (written, then reloaded) | 15 |
| `data/fig6/osmnode_contacts.csv` | `amenity`, `service`, `shop`, `tourism`, `day`, `stime`, `dids`, `lon`, `lat`, `tl7` | 01 (written, then reloaded) | 15 |
| `data/fig6/homework_contacts.csv` | `day`, `stime`, `tl{n}`, `lon`, `lat`, `dids`, `is_home`, `is_work` | 01 (written, then reloaded) | none — not read by 15 |
| `data/fig6/osmpolygonline_contacts.csv` | `day`, `stime`, `dids`, `lon`, `lat`, `tl7`, plus many OSM feature columns (`cn_poi.*`, duplicate `.1` columns dropped) | 01 (written, then reloaded) | none — not read by 15 |
| `data/figs1/map_pings_*.csv` | `day`, `stime`, `lon`, `lat`, plus `did`/`tl8` (present but unused by 02, dropped for public release) — exists for 2 days per city (the event day and its non-event baseline exactly 7 days earlier, both rendered as separate Fig S1 panels per the caption); city names in the *filename* (not the data) are ASCII-transliterated (`city.lower().replace('ä','ae').replace('ö','oe').replace('ü','ue')` — so `Köln`→`koeln`, `Düsseldorf`→`duesseldorf`) since Zenodo rejects non-ASCII filenames; same convention in `01`, `02`, `15` wherever a city name feeds a path instead of a data value | 01 | 02, 15 (both days) |

**Reproducibility from the public/redacted export:** every column `15_data_zenodo.ipynb` drops or hashes for privacy is, by the above, either not read at all by notebooks 02–14, or read only for grouping/joining (device-ID hashing doesn't change counts, distances, or classifications). The one exception is `11_figs8.ipynb`: four bare-display cells (`set(data_osm2[...].tl)` and similar) use the dropped `tl` column purely to let the *original author* discover which tile ID to hardcode into `tile_c` later — those specific cells error out if run against the redacted export, but the notebook's actual saved output (the worked reverse-geocoding example) doesn't depend on them, since the hardcoded `tile_c` values are already in the notebook. Net effect: notebooks 02, 03, 04, 06, 07, 08, 09, 10, 13, 14 (plus the no-data-dependency 05) reproduce byte-identical output from the public export alone; 11 does too, provided a reader skips those four inspection cells (or just treats their `AttributeError` as expected and moves on to the next cell).

**Empirically confirmed**, not just argued from the column tables above: ran
02–14 headlessly against a real Zenodo download swapped in as `data/`
(00/01 skipped, dead DB; 15 skipped, writes into hard-rule-protected
`zenodo/data/` and is the wrong direction — it *produces* this export, so
running it against its own output would just error on already-redacted
columns). Every plot and every pasted markdown table matched, modulo the
already-catalogued non-determinism sources (PDF timestamps, hash-order pixel
jitter, jitter/CI-band plots) — except the two genuine findings written up
above (the Fig S10 pair-sampling caveat and the missing DoKomi plot files,
now fixed).

**`12_figs10.ipynb` is the one exception to "byte-identical from the public export."** It does have a data dependency (`data/fig5/follow_didpairs.csv`) — a prior version of this section wrongly grouped it with `05` as having none. Fig S10's example heatmap picks its 25 illustrative device pairs per stability category via `random.seed(1); random.sample(sorted(x), nplot)`, sorting on the string-valued `pair` column. Since Zenodo one-way-hashes device-pair identifiers differently than the internal pipeline (see `zenodo_description.html`), `sorted(x)` orders differently against the public export, so a different (but equally valid) subset of real pairs gets illustrated — confirmed via pixel diff against the internally-produced version: same image dimensions, but 34% of pixels differ (max channel delta 234), because entire example-pair rows show different presence patterns. Not a bug, and not even a lucky coincidence — Fig S10 is a schematic (blank y-axis labels, no real identities shown), and the dense-recurrent-vs-sparse-random property it illustrates is guaranteed by construction regardless of which 25 pairs get sampled: `stability=0` ("random") pairs are co-located on exactly 1 day out of the 98-day period by definition (every one of the 1,922,553 candidates, confirmed directly: mean/min/max all 1.0), while the notebook only samples "recurrent" pairs from the subset pre-filtered to `≥30` days on (4,574 of 151,789 qualify). Any 25-pair sample will always show one dot per random-category row against a ≥30%-filled row for every recurrent-category one. This means Fig S10 is the one figure in the pipeline whose specific rendered content isn't reproducible byte/pixel-for-pixel from the public data alone — but its actual message is robust to that by design.

## Preparing a Zenodo re-upload

`zenodo/data/`'s contents get uploaded to Zenodo under the name `data/` (see
"Environment" and `data/README.md`). Before zipping: re-run
`15_data_zenodo.ipynb` so `zenodo/data/` reflects its current code, and
check for stray files it doesn't produce (`find zenodo/data -type f | wc -l`
should match the count of files the notebook's `to_csv`/`copyfile` calls
account for — see the "Data files" table above for what's expected).

Zip it from inside `zenodo/` — since `zenodo/data/` already sits one level
above where the archive's top-level folder needs to be, no copying out of
the repo or renaming is needed (unlike the old `data_zenodo/` layout):

```bash
cd zenodo
zip -r data.zip data -x '*.DS_Store'
```

`-x '*.DS_Store'` matters — a `.DS_Store` has shown up inside `zenodo/data/`
before (from just having Finder open on it), and it'll otherwise get zipped
in. Using the command-line `zip` here (rather than Finder's "Compress")
also avoids the `__MACOSX/` junk folder a Finder-created zip can carry, and
avoids mojibake in non-ASCII filenames (`Köln` etc.) that Finder's zip has
mangled before. After zipping, sanity-check with `unzip -l zenodo/data.zip`:
top-level folder should be `data/`, no `__MACOSX`/`.DS_Store` entries,
non-ASCII filenames intact.

## Environment

- `.venv` has `jupyter`/`nbconvert` installed (`requirements.txt`).
- **The live PostgreSQL DB no longer exists.** `00_metadata.ipynb` and
  `01_data.ipynb` query it in places and those specific query cells can
  never be re-executed again, by anyone. `.env` still holds the (now-dead)
  `DB_USR`/`DB_PWD` vars; ignore them.
- `15_data_zenodo.ipynb` has **no DB dependency at all** — it only reads
  CSVs from `data/` and writes to `zenodo/data/`. Treat it exactly like
  02–14 for verification purposes (diff target is `zenodo/data/` instead
  of `plots/`).
- Notebooks 02–14 only read pre-processed CSVs/files already sitting in
  `data/` (written by 00/01 back when the DB existed) — fully
  re-executable, safe to verify by diffing outputs.

## Verifying a cleanup pass

For notebooks 02–14 and 15 (no DB dependency):

1. Before editing: note current outputs — plot file hashes in the relevant
   `plots/<figX>/` subfolder (or `zenodo/data/` for notebook 15), and any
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
code included. Confirmed for `08_fig3_tabs8.ipynb`: three independent runs
of the pre-edit notebook produced three different image hashes, with
differing pixels spread across the whole plot area (tens of thousands of
pixels, not a localized edge) — that spread pattern is the tell versus a
real regression. Same diagnostic as before: rerun the pre-edit notebook
(from git) a couple of times and confirm it disagrees with itself too.

The string-hash-order issue (see `set(vac_data.city)` above) also shows up
as `dict(zip(list(set(some_strings)), some_color_list))` — a common
idiom for building a category→color lookup. Confirmed in
`09_fig4_figs9_tabs9.ipynb`: a `cats_clus` inspection dataframe's `color`
column differed between runs because `cats` was a list of OSM key prefix
strings. Before treating this as a bug, check whether the resulting
mapping actually reaches a saved figure/table, or only an inert column in
a bare-display inspection cell — trace it downstream rather than assuming.
Also note: this same idiom is perfectly deterministic when `cats` holds
small integers instead of strings (CPython hashes small ints to
themselves, so `set()` order over them never varies) — same code shape,
different risk depending on the element type.

The same issue also hits `set()`/`dict` keyed on `datetime.date` (or
`datetime`) objects, not just `str`/`bytes` — confirmed by checking
directly: `hash(date(2024,7,5))` returns a different value every Python
process (`date.__hash__` is computed from the object's packed byte-state,
which rides the same per-process hash randomization as `str`/`bytes`).
`03_fig1_figs3_figs4.ipynb`'s `ax.set_xticks(list(set(cities_wd_baseline.day)))`
(and the `germany_wd_baseline`/`germany_baseline` equivalents) hits this:
re-running the notebook draws the x-axis tick marks and date labels in a
different order every time. Confirmed harmless here specifically because
tick marks/labels are opaque and non-overlapping — a different draw order
produces byte-different PDF content streams (the tick-drawing commands
reordered, plus an occasional redundant no-op line-width reset depending
on where the reordering lands) but a pixel-identical JPG. Verified by
decompressing both PDFs' content streams and diffing as a multiset of
lines rather than positionally — same lines, same counts (modulo that one
harmless redundant state reset), just shuffled. Don't assume this
generalizes to every `set()`-of-dates case, though: it's only harmless
because these specific elements don't overlap or blend — the same pattern
with semi-transparent fill regions (see `set(vac_data.city)` above) does
change pixels.

`sns.lineplot(...)` on *unaggregated* data also draws a bootstrapped
confidence-interval band by default (`errorbar=('ci', 95)`, no `errorbar=`
override) — another unseeded-randomness source, confirmed the same way in
`10_figs7_tabs8.ipynb` (three runs of the unmodified notebook, three
different image hashes for that one plot). Contrast with a `lineplot`/
`relplot(kind="line")` fed already-aggregated data (e.g.
`.groupby(...).mean().reset_index()` first) — no CI band to bootstrap,
fully deterministic. When a saved figure differs and the plotting call is
a seaborn line/strip/violin/swarm plot, check whether it's the
jitter-points or the CI-band case before assuming a regression.

Also confirmed in `14_fig6_figs12_figs13_tabs13.ipynb`'s Fig 6 panel B
(`plots/fig6/contacts_nationwide_poi_clustering3.{jpg,pdf}`): its
`sns.lineplot(data=for_heatmap9_r, ..., errorbar=('ci',95), err_style='band')`
call feeds unaggregated per-Friday data, same mechanism as `10`. First
suspected (wrongly) to be a `dict(zip(list(set(cats)), clist))` color
reassignment elsewhere in the same notebook, since that idiom is also
present here and matches a different confirmed non-determinism pattern
(see the `cats_clus`/`09` entry above) — ruled out by direct pixel diffing:
line/marker colors were pixel-identical between runs (socializing=red,
shopping=green, routine=blue, unchanged), and the actual differing pixels
(moderate magnitude, max channel delta 52, spread across the whole plot
area rather than confined to one color) matched the shaded CI band's
extent, not a category-to-color swap. Lesson: two non-determinism sources
can coexist in the same notebook — confirm which one actually produced a
specific diff (e.g. by pixel-comparing the two images) rather than
attributing it to whichever cataloged cause is closest at hand.

A file with raw `lon`/`lat` float columns that just pass through a
`read_csv` → merge/concat → `to_csv` round trip (no arithmetic on them) can
still differ in the last one or two decimal digits between runs (~1e-14
absolute, i.e. float64 last-bit noise from serialization, not a real value
change) — confirmed in `01_data.ipynb`'s Fig 3 table
(`contacts_cities_stadiums.csv`) by rounding both versions' `lon`/`lat` to
9 decimals and confirming the two files are then an exact multiset match
(same rows, same counts, order-independent) even though a raw line-level
`diff` shows thousands of differing lines. The same self-merge can also
tie-break rows sharing identical `day`/`stime`/`tl7` in a different order
between runs (a variant of the string-hash-order issue above, since the
join is keyed partly on string columns) — check row-multiset equality
(pandas `value_counts()` on the whole row, after rounding any float
columns) rather than a positional line diff whenever a file has passthrough
floats or came out of a many-to-many self-merge.

A file that's the direct output of `DataFrame.to_csv()` with no arithmetic
involved at all can still fail a raw byte-diff purely on line endings —
confirmed while verifying `00_metadata.ipynb`'s literal-only tables
(`stadium_data.csv`, `event_data.csv`, `euro2024_match_data.csv`: hardcoded
Python lists, no DB, no randomness). The on-disk versions of those 3 files
are CRLF; re-running the exact same code (both the cleaned-up version and,
checked directly, the original pre-cleanup version too) in this environment
writes LF. This isn't a code difference or environment drift introduced by
cleanup — it's just how these particular files happened to get written
originally (probably a different pandas version or OS at the time), and
it's orthogonal to `to_csv`'s actual argument/dtype handling. Confirmed via
`pandas.DataFrame.equals()` after `read_csv` on both sides (line endings are
invisible to `read_csv`) rather than a byte or line diff. Only 2 of the 9
files in `data/metadata/` are LF (`panel_data_germany.csv`,
`vacation_data.csv`) — the rest are CRLF — so don't assume a whole
directory shares one convention; check per file.

**Two rendering gotchas that aren't non-determinism** (deterministic, same
output every run, but easy to get wrong or misread) — found while adding
the dotted/solid German-match lines to Fig 4 panels B–D
(`09_fig4_figs9_tabs9.ipynb`):
- A dashed/dotted matplotlib line (`linestyle=':'`) exported to PDF can
  change appearance after Inkscape's "ungroup" operation — the dash
  pattern lives inside nested coordinate transforms that don't survive
  Inkscape's transform-flattening reliably. Setting `dash_capstyle='round'`
  fixed one visual symptom (dots rendering as tiny rectangles) but not
  this one. The robust fix used here: don't use a dashed stroke at all —
  draw the "dotted" line as plain filled circles at evenly-interpolated
  points along each segment instead (see `plot_by_germany` in Fig 4
  panels B–D). Confirmed no `d` (dash-array) operator remains anywhere in
  that PDF's content stream. If a dashed/dotted line is ever needed again
  in a figure meant for Inkscape editing, prefer this pattern over
  `linestyle=':'`/`'--'` from the start.
- A `Line2D` legend handle with multiple data points (e.g. several `(x,
  0)` points used to make a legend swatch show a *row* of dots instead of
  one) still collapses to a single marker unless `numpoints` is passed
  explicitly to `legend()`/`fig.legend()` — `rcParams['legend.numpoints']`
  defaults to 1 regardless of how many points the handle actually has.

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

For `00_metadata.ipynb` and `01_data.ipynb` (DB partially gone) — both are
done as of this cleanup pass; kept here as reference for the methodology
used, in case similar DB-segment-aware cleanup is ever needed again:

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

## Before handing a notebook off for commit

- **Every code cell gets a one-line leading `#` comment** stating what it
  does, if it doesn't already start with one. Markdown section headers
  don't substitute for this — it's per-cell, not per-section.
- **Clear stored cell outputs *and* cell metadata** before the user commits,
  for any notebook that's fully reproducible from `data/` (02–14, 15) — a
  reader can always rerun it to see results again, and clean diffs are
  worth more than stale embedded output:
  ```bash
  jupyter nbconvert --clear-output --to notebook --inplace \
    --ClearMetadataPreprocessor.enabled=True \
    --ClearMetadataPreprocessor.clear_notebook_metadata=False \
    <notebook>.ipynb
  ```
  Plain `--clear-output` alone clears `outputs`/`execution_count` but
  leaves each cell's `metadata.execution` block (wall-clock
  `iopub.execute_input`/`shell.execute_reply` timestamps from the last
  run) behind — that block changes on every re-execution regardless of
  whether anything meaningful changed, so it shows up as pure noise in
  every future diff if left in. `clear_notebook_metadata=False` is
  required — leave it at the default (`True`) and it also wipes the
  notebook-level `kernelspec`/`language_info`, which you want to keep (the
  kernel a reader should use to open the file).
- **Exception: `00_metadata.ipynb` and `01_data.ipynb`.** Their DB-derived
  cell outputs can never be regenerated (the DB is dead) — clearing them
  would permanently destroy information. Do not clear outputs there without
  explicitly checking with the user first. Both are done as of this cleanup
  pass — neither turned out to have any stored outputs at all to begin with
  (nothing to preserve or destroy either way, confirmed by inspecting each
  pre-edit backup before touching it), so only cell *metadata* was cleared
  for each, same as every other notebook.
- Do this as the last step, after verification is already done — it's a
  metadata-only change (comments, stored outputs) that can't affect
  computed results, so it doesn't need its own re-execute-and-diff pass,
  just a quick re-run to confirm nothing broke syntactically before
  clearing.

## Table cells: standardize on print-to-markdown

Some notebooks (04) already follow the pattern: compute a dataframe →
bare display for inspection → a dedicated `print(df.to_markdown())` cell →
a markdown cell right after with that exact text pasted in (this is what
becomes a paper table, e.g. Table S2). `06`'s Table S4 is a variant of the
same idea rather than a literal instance: `print(model.summary())` on a
`statsmodels` regression result (not a dataframe, no `.to_markdown()`),
pasted into a markdown cell — but trimmed down to just the "Coefficients"
sub-table, since that's the only part that corresponds to Table S4; the
surrounding metadata/fit-statistics/diagnostics blocks `summary()` also
prints aren't part of the paper table and were removed from the pasted
cell (not from the code, which still prints the full summary at
execution time — see the `model.summary()` non-determinism note below for
why that's fine to leave uncleared in the live console output). `07`'s
`to_plot2`/`to_plot3` reference tables are the opposite case: real
dataframes that were briefly given the print-to-markdown treatment before
being confirmed not to correspond to any numbered paper table at all, and
had it removed again — a bare dataframe display, or nothing, is correct
for a reference table that isn't itself a paper table.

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

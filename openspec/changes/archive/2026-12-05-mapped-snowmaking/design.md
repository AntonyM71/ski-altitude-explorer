# Design

## Context

- **What exists:**
  - The site is built weekly by `deploy.yml`: `fetch.py` downloads OpenSkiMap, then `build_stats.py` writes `data/ski_area_stats.json` and one `data/runs/<domain>.json` per domain.
  - The quarterly `snow-aspect.yml` workflow already publishes a release file (`snow-aspect-latest`) that the deploy downloads. That is the pattern to copy.
  - OpenSkiMap doesn't export snow guns, so they come from OpenStreetMap directly.
- **The prototype** (scratchpad `cannon_snap.py`, 2026-12-05):
  - One Overpass query, `nwr["man_made"="snow_cannon"]; out center;`, returned 12,049 features (1.7 MB) in seconds.
  - Snapping them to OpenSkiMap's downhill runs at 40 m put a gun on 3,915 runs.
  - Neighbouring guns on a run are 64 m apart at the median, 94 m at the 75th percentile and 172 m at the 90th.
  - On runs over 500 m with a gun, coverage at ±75 m is bimodal, concentrated at 0–20% and 90–100%.

## Goals / Non-Goals

**Goals:**
- Use one quarterly fetch, a build-time snap, and a single per-run flag derived from coverage.
- Keep the threshold in one place, so changing `COVERED` needs no change to the page.

**Non-Goals:**
- **A "partly covered" class.** Coverage is stored, so it can be added without a rebuild of the pipeline.
- **Snowmaking in the snow line, aspect adjustment or busyness model.**
- **Piste areas (polygons).**
- **Grade-filtered snowmaking statistics.** Domain totals only.
- **Judging how complete a resort's mapping is.** The gun count is shown, and the reader judges.

## Decisions

1. **Fetching: `snow_cannons.py`, standard library only.**
   - It uses `urllib`, against `overpass-api.de` with one fallback mirror.
   - **Retries:** at 30, 60, 120 and 240 s on 429, 502 or 504, or an unparsable body. (Overpass answers "at capacity" with a 502 page, as seen in the prototype.)
   - **Output:** `snow_cannons.json`, holding `{"fetched", "count", "source", "points": [[lon, lat], ...]}` with coordinates to 6 decimal places, so about 300 KB.
   - **Failure:** under `MIN_CANNONS` (5,000), it exits 1 without writing. The `.part` file is written and then replaced, as in `snow_aspect.py`.
   - **Why not OpenSkiMap's `snowmaking` tag:** it is set on fewer than 1% of runs, and missing from every resort we have observations for.
   - **Why not a planet extract:** gigabytes to download, for 12,000 points.

2. **Workflow: a second job in `snow-aspect.yml`, named "cannons".**
   - The workflow is renamed "Quarterly data refresh", with the same schedule.
   - The job runs `snow_cannons.py`, creates `snow-cannons-latest` if it's missing (with `--latest=false`), uploads with `--clobber`, writes the count and date into the notes, and triggers `deploy.yml`.
   - **It publishes every time, without a comparison:** OpenStreetMap changes between quarters anyway.
   - **Why a job:** it is independent of the aspect re-fit, so one failing doesn't block the other.
   - **Alternative rejected:** fetching at every deploy. That means a weekly external call to a rate-limited free service, and it could fail the deploy.

3. **Deploy:**
   - A step after the aspect constants runs `gh release download snow-cannons-latest -p snow_cannons.json -D data --clobber`.
   - If that fails, it logs "No snow guns published: building without snowmaking" and carries on.
   - Nothing is committed to the repository: the file changes each quarter, and the site degrades cleanly without it.

4. **Snapping in `build_stats.py`:**
   - A grid index of guns, with `GRID_DEG` = 0.002° cells; each run's vertices look up their cell and its neighbours.
   - For each nearby gun, find the closest point on the run's segments, in metres from a local equirectangular projection (as `segments()` already does).
   - The gun counts if it is within `GUN_SNAP_M` (named apart from the existing `SNAP_M`, which joins ski areas), at its distance along the run. Cells are sampled along each segment, not only at vertices, so a gun beside a long segment is found.
   - It works on OpenSkiMap's run pieces, the unit the build already uses: a named run split into pieces gets a flag per piece.
   - **Why at build time:** it needs the current run geometry, and costs seconds. Snapping inside the quarterly job would tie gun positions to run IDs that change weekly.

5. **Coverage:**
   - A function `coverage(chainages, length, reach)` merges the intervals `[c − reach, c + reach]`, clipped to `[0, length]`.
   - `REACH_M` = 75 m is about half the 75th–90th percentile gap. Guns spaced normally cover their whole run, while an isolated gun covers 150 m.
   - `COVERED` = 0.5: coverage peaks at 10–20% and at 90–100%, with a flat middle, so the cut-off is a judgement. Moving it 10 points moves about 120 of the roughly 2,000 gunned runs over 500 m (decision 021).
   - **Alternatives rejected:**
     - guns per km, which counts clustered guns on one section as full coverage;
     - first-to-last span, which treats one gun at each end as full coverage.

6. **Data written:**
   - **Run JSON:** `"g"` (gun count) and `"cv"` (coverage, to 2 decimal places), only when g > 0.
   - **Domain:**
     - `"smk"`: km of runs with `cv >= COVERED`;
     - `"sg"`: the count of distinct guns, taken as the union of the gun indices over the domain's runs.
     - Linked domains combine their members' guns the same way, through gun indices, so a shared gun isn't counted twice.
   - **Top level:** `"snowmaking": {"covered": COVERED, "fetched": <date>, "count": <points>}`, present only when the points file was loaded.
   - The page derives the flag from `cv >= snowmaking.covered`, and treats a missing `snowmaking` key as no information.

7. **Page:**
   - **Run popup:** a line reading "Mapped snowmaking · 14 guns, 93% of its length", or "No snowmaking mapped (2 guns, 20% of its length)", or "No snowmaking mapped".
   - **Domain statistics:** a line reading "Mapped snowmaking: 42 km (31%) · 456 guns mapped", or "No snowmaking mapped".
   - **About box:** a paragraph and an OpenStreetMap credit. OpenStreetMap is already credited through OpenSkiMap, and this extends that credit to the guns.

8. **The map outline:**
   - **Data:** `runFeatures` adds `s: 1` to the pieces of a run with `cv >= snowmaking.covered`.
   - **Layer:** a new layer, `runs-snowmaking`, sits below `runs-casing`. It draws only features with `s`, in ice-cyan `#3fe6ff` (the paler `#9be8ff` read as white beside the casing), with `line-blur` 0.5. It is about 6–8 px wider than the casing at every zoom, so it shows as a halo outside the white edge.
   - **Fading:** its opacity follows the run's `a` state, so it fades below the snow line as the run does.
   - **Toggle:** the "Snowmaking" checkbox is a pill beside "Adjust for aspect", shown only when the stats carry a `snowmaking` block. It sets the layer's visibility, so the run data needn't be rebuilt. `applyUrlState` and `writeUrl` handle `sm=0`, the same way as `aspect=0`. (`snow` already holds the snow line in links.)
   - **Alternatives rejected:**
     - a dashed line, which is unclear at low zoom and fights the grade colour;
     - recolouring the runs, which clashes with grades and with the busyness overlay;
     - a toggle in the map legend, because the user chose to keep it beside the aspect toggle.

## Risks / Trade-offs

- **Mapping is uneven.** At some resorts, mapped guns are a fraction of the real ones (decision 021 gives counts). → The wording "mapped" throughout, the "no snowmaking mapped" wording, the gun count per domain, and the About text.
- **Overpass is free and rate-limited.** → One query a quarter, with backoff and a mirror. A failed job keeps the last published file.
- **A gun between two runs counts for both,** so a gun at a crossing adds a little coverage to a run it doesn't serve. → One gun covers 150 m, well under `COVERED` on any run over 300 m. Very short pieces can still flip.
- **Run pieces:** a short connector piece next to a gunned run can be flagged although the main run isn't. → Accepted. It's visible per piece, and the statistics are by km.
- **The prototype's numbers came from one snapshot.** → Decision 021 records them, with the date.

## Migration Plan

1. Merge. Then dispatch the quarterly workflow by hand once, to publish the first `snow-cannons-latest`. It triggers a deploy.
2. **Rollback:** delete the release asset. The next deploy builds without snowmaking information.

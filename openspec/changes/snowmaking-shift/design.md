# Design

## Context

- **What exists** (branch `snowmaking-shift-adr`, to merge first):
  - `snowmaking_shift.py`, which has `fetch_hourly` (Open-Meteo archive, ERA5-Land, `elevation=` lapse correction, cached in `data/coldhours/`, six 429 retries), `cold_hours` (seasons and the `COMPLETE` rule) and `s_for` (the clamped line).
  - The committed fit `snowmaking_shift.json`: `{intercept, slope, hours_min, hours_max, threshold_c, …}`.
- **The site:**
  - `build_stats.py` already writes, per domain, `median_alt`, `hist`/`gh` and the aspect variants `aa`/`hist_eq`/`gh_eq`, using `shift_bins(bins, s)`. Runs carry `cv`, and the top level carries `snowmaking.covered`.
  - In `index.html`, rankings (around line 776) and the domain histogram (around line 1147) both read `histOf(a)`/`ghOf(a)`. The map (`runFeatures`, `areaFeatures`) and the run profile add `shiftOf(r)` to the threshold.
- **The quarterly workflow** `snow-aspect.yml` has two independent jobs, `refit` and `cannons`. Each publishes a release asset that `deploy.yml` downloads, the pattern to copy in a workflow of its own.
- **The live statistics** list 192 of 5,351 domains with `smk` > 0. Each entry already has `id`, `lat`, `lon` and `median_alt`.
- **Open-Meteo's free tier** allowed about 25 twenty-year hourly requests an hour in the research. Ten-year requests are half the weight, so a first fill of about 190 domains takes about 4 hours of quota.

## Goals / Non-Goals

**Goals:**
- One weather request per gunned domain per few years, none from the page.
- The page changes only by a term in `shiftOf` and a choice of histogram.

**Non-Goals:**
- **S recomputed at the slider's altitude.** One S per domain, at its median altitude.
- **A capacity cap, ice, or per-run S.**
- **Re-fitting the constants.** They come from Spandre's fixed 1986–2005 table, so they don't change quarterly.

## Decisions

1. **The job reads the deployed statistics, not a fresh build.**
   - It downloads `https://antonym71.github.io/ski-altitude-explorer/data/ski_area_stats.json` and takes domains with `smk` > 0.
   - *Why:* rebuilding needs the 1 GB OpenSkiMap download and the snow guns. The deployed file already has what's needed.
   - *Cost:* a domain newly gunned by this quarter's `cannons` job waits a quarter for S. That's acceptable, and the spec says so.
   - *Alternative:* run the job after a deploy, chained with `workflow_run`. That's more moving parts for a one-quarter lag.

2. **`snowmaking_shift.py --domains OUT`** (the existing module, a new entry point):
   - **Inputs:** the stats file, and the previous published hours if any.
   - **Window:** the `WINTERS` (10) most recent complete seasons for the hemisphere. A season is complete when its end date is past.
   - **Refetch rule:** see the spec (`STALE_YEARS` 3, `ALT_TOL_M` 100).
   - **New domains first,** then the stalest, so a cut-short run spends quota where S is missing.
   - **On a 429 that survives `fetch_hourly`'s retries,** it stops the loop, writes, and exits 0. It logs "N of M domains remaining".
   - **Output** `snow_coldhours.json`: `{"fetched", "winters": WINTERS, "source", "domains": {id: {"hours", "alt", "seasons": [first, last], "n"}}}`. Domains that came back with no complete season are left out.
   - *Why the same module:* it reuses `fetch_hourly`/`cold_hours`, with no new dependency.

3. **Its own daily workflow `snow-coldhours.yml`** (job `coldhours`):
   - **Steps:** download the previous `snow_coldhours.json` from `snow-coldhours-latest` (or start empty), run the script, then publish and trigger a deploy only if `domains` changed. The comparison is `jq -S .domains` on both files.
   - **Polite to Open-Meteo:** a 10-winter hourly request counts as about 260 free-tier calls (limits: 5,000 an hour, 10,000 a day, per address, and a runner's address is shared). So a run fetches at most `MAX_FETCH` (15) domains, about 3,900 calls, and stops at the first 429 with no retry. Timeout 20 min.
   - **Daily, not quarterly:** at 15 a day, the first fill of about 190 domains takes about two weeks (less when seeded with a local run's file by `gh release upload`). After that most days make no request, and domains newly gunned by the quarterly snow guns get S within days. *Alternative:* quarterly with long retries, rejected for hammering a shared quota and filling over a year.
   - **Cache:** `data/coldhours/` is not kept between runs. The published file is the cache.

4. **Build** (`build_stats.py`):
   - It loads `data/snow_coldhours.json` if present. For each domain with hours and `smk` > 0, it sets `ss = round(s_for(hours, SHIFT))`, importing `s_for` from `snowmaking_shift` so the line lives in one place.
   - It splits the domain's existing altitude bins into flagged-run and other-run bins (flagged = `cv ≥ COVERED`). Flagged bins go through `shift_bins(bins, -ss)`, which counts them S higher.
   - It writes `hist_sm`/`gh_sm`, and the same from the equivalent-altitude bins as `hist_eq_sm`/`gh_eq_sm`. Equivalent-altitude flagged bins are shifted by both A and S.
   - The top level gets `snowmaking.shift: {source, fitted}` only when some domain has `ss`.
   - *Why precompute:* it reuses `shift_bins`, the page gets no JS copy of it, and it adds about 190 domains × 4 small dicts.
   - *Alternative:* store only the flagged bins and shift in JS. Smaller output, but a second implementation of `shift_bins`.

5. **Page:**
   - **One checkbox, the existing `#sm`,** now unticked by default. Ticked, it outlines (as now) and counts S. *Why:* the owner's decision, 2026-12-21; two boxes for one idea confused.
   - **Map and profile:** `const smOn = () => $("#sm").checked`, and `shiftOf` becomes `(aspect term) - (smOn() && smRun(r) ? selectedS() : 0)`. That covers `runFeatures` and the profile at once. `areaFeatures` is unaffected, because areas have no `cv`.
   - **Statistics, ranking and histogram:** `histOf(a)`/`ghOf(a)` pick the `_sm` variants when `smOn() && a.ss`. Every caller, rankings (around line 776) and the domain histogram (around line 1147), then agrees with the map, as aspect already does.
   - **Title and note:** the title gains "counting snowmaking". A domain with flagged runs but no `ss` gets the note "Snowmaking not counted for this domain yet".
   - **URL:** `sm=1` when on; at load, ticked only for `sm=1`, so old `sm=0` links still mean off.
   - **Popup:** for a flagged run with `ss` and the box ticked, the line "Kept open by snowmaking in most winters, if the guns run (S ≈ N m)".

## Risks / Trade-offs

- **[Rate limit blocks the first fill]** → domains are fetched in priority order and partial results are published. Reruns finish it; it can also be filled locally once.
- **[Open-Meteo changes its free tier or wet-bulb variable]** → the job fails, and the last published file stays. S persists until hours are `STALE_YEARS` old. The page is unaffected.
- **[Valley-basin and summit domains get wrong hours]** (decision 022: Tahoe, Thredbo Village too warm). Since S is clamped, the error is bounded to about 500–1,280 m. Recorded, not corrected.
- **[Deployed statistics unreachable]** (Pages down or renamed) → the job fails before fetching. Nothing is published.
- **[Ranking rewards mapping, not just guns]** → a domain whose guns aren't mapped gains nothing, so it ranks lower when the box is ticked than one with the same guns mapped. Off by default, and the About box says a run with no guns mapped gains nothing.
- **[Outlines off by default]** → visitors who relied on the default outline must tick the box. Accepted with the merge.
- **[S overstates on gun-poor domains]** → the About box says S is the most snowmaking can do with enough capacity.

## Migration Plan

1. Merge `snowmaking-shift-adr`, which brings decision 022, the module and the fit.
2. Ship the build and page changes. With no published hours, nothing shows (the "Nothing published yet" scenario).
3. Seed `snow-coldhours-latest` with a local run's file, then let the daily job fill the rest. Each run that changes the file deploys.
4. Render the before-and-after maps (`busyness-engine/bin/mapdiff.mjs`) for a few gunned domains. Mark decision 022 as Accepted.

**Rollback:** delete the `snow-coldhours-latest` release and redeploy. The checkbox goes back to outlining only.

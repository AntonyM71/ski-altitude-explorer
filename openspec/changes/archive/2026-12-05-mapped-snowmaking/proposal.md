# Proposal

## Why

Snowmaking shapes a piste's snow as much as its altitude or aspect does: machine-made runs are firmer and icier, and they stay open when natural snow is thin. Owner observations match it (decision 020's icy runs are mostly gunned). OpenSkiMap's own `snowmaking` tag is too sparse to use (1,541 of 230,617 runs), but OpenStreetMap maps about 12,000 individual snow guns (`man_made=snow_cannon`). Snapped to runs, they show which runs have snowmaking where the guns are mapped. Mapping is uneven: some resorts are well mapped, and others have a fraction of their guns. So the site must say "mapped snowmaking", never "no snowmaking".

## What Changes

- A quarterly job fetches every `man_made=snow_cannon` point from OpenStreetMap (one Overpass query, about 1.7 MB) and publishes it as a release file. The job refuses a fetch that is implausibly small.
- The deploy downloads the published points. With none published, the site builds with no snowmaking information, and says nothing about it.
- The build snaps each gun to the downhill runs near it. Each gun covers a stretch of run either side of itself. A run whose length is mostly covered gets the **mapped snowmaking** flag.
- Runs without the flag are "not mapped", not "no snowmaking".
- The run popup shows whether a run has mapped snowmaking, with its gun count and covered share.
- The domain statistics show mapped-snowmaking km and the number of guns mapped, so a reader can judge how complete the mapping is.
- The piste map outlines runs with mapped snowmaking. A "Snowmaking" checkbox beside "Adjust for aspect" switches the outline, and it's on by default.
- The About box explains what "mapped snowmaking" means, and credits OpenStreetMap.
- Decision record 021 records the evidence and the threshold.

## Capabilities

### New Capabilities
- `mapped-snowmaking`: which runs have snowmaking according to mapped snow guns. Covers fetching and publishing the gun points, snapping them to runs, the coverage threshold, and how the site reports it, including its limits.

### Modified Capabilities
None. The snow-aspect About text already says snowmaking isn't accounted for in the snow line, and that stays true.

## Impact

- **New script:** `snow_cannons.py` fetches, checks and writes the points.
- **`.github/workflows/snow-aspect.yml`:** the quarterly workflow gains a job to fetch and publish the guns.
- **`.github/workflows/deploy.yml`:** a new step downloads the published points.
- **`build_stats.py`:**
  - snapping and coverage per run;
  - a flag, gun count and coverage in each run's JSON;
  - mapped km and gun count per domain.
- **`index.html`:** the run popup, the domain statistics, the About box, a map outline layer, and a checkbox kept in the URL (`sm=0`).
- **Tests:** new tests for the coverage maths, the snapping and the fetch check.
- **Docs:** a new decision record 021 (indexed in `docs/decisions/README.md`), and the README.
- **New external dependency:** the Overpass API, called once a quarter. It is rate-limited and often busy, so the job retries with backoff and keeps the last published file on failure.

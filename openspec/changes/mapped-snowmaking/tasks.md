# Tasks

## 1. Fetching the guns

- [x] 1.1 Write `tests/test_snow_cannons.py` first, and see it fail. Cover:
  - parsing an Overpass response, with nodes by `lat`/`lon` and ways and relations by `center`;
  - refusing fewer than `MIN_CANNONS` points without writing the output;
  - retrying after a 502 "at capacity" response, using a stubbed opener and no network.
- [x] 1.2 Implement `snow_cannons.py`, standard library only (`MIN_CANNONS` = 5,000, backoff at 30/60/120/240 s, one mirror, `.part` then replace, `--out`). Verify: the 1.1 tests pass, and `ruff check snow_cannons.py` is clean.
- [x] 1.3 Run `uv run python snow_cannons.py --out data/snow_cannons.json` once for real. Verify: about 12,000 points, a file of about 300 KB, and the `fetched` date set.

## 2. Snapping and coverage in the build

- [x] 2.1 Write `tests/test_build_snowmaking.py` first, and see it fail. Cover:
  - `coverage()`: evenly spaced guns give 100%; one gun in the middle of a 1 km run gives 15%; overlapping stretches count once; a gun at the end is clipped to the run;
  - snapping: a gun 30 m from a run counts at the nearest point along it; one at 50 m doesn't count; one between two runs counts for both;
  - domain gun counts: a gun shared by two runs counts once.
- [x] 2.2 Add to `build_stats.py`:
  - `GUN_SNAP_M` = 40, `REACH_M` = 75, `COVERED` = 0.5 and `GRID_DEG` = 0.002;
  - loading `data/snow_cannons.json` when it exists;
  - a grid index, and per-run snapping and `coverage()`;
  - `"g"`/`"cv"` in each run's JSON (only when g > 0);
  - `"smk"`/`"sg"` per domain, with linked domains taking the union of gun indices;
  - a top-level `"snowmaking"` block, only when the points were loaded.

  Verify: the 2.1 tests and the existing suite pass (`uv run pytest`).
- [x] 2.3 Build locally with and without `data/snow_cannons.json`. Verify:
  - **without:** the output has no `"snowmaking"` key and no `g`/`cv`/`smk`/`sg` fields;
  - **with:** the build time rises by under a minute, and one well-mapped domain's figures match the prototype's (± pieces).

## 3. The page

- [x] 3.1 In `index.html`:
  - the run popup line (mapped snowmaking with guns and coverage; "No snowmaking mapped", with guns and coverage when there are any);
  - the domain statistics line (km, share, gun count, or "No snowmaking mapped");
  - all of it hidden when the stats have no `"snowmaking"` block.
- [x] 3.2 Add an About box paragraph on mapped snowmaking and its limits, crediting OpenStreetMap contributors.
- [x] 3.3 Add the map outline:
  - `s: 1` on flagged run pieces in `runFeatures`;
  - a `runs-snowmaking` halo layer under `runs-casing` (`#3fe6ff`, blurred, 6–8 px wider, with opacity following `a`);
  - a "Snowmaking" checkbox pill beside "Adjust for aspect", ticked by default and hidden without data;
  - `sm=0` in `applyUrlState`/`writeUrl`.

  Verify: in a domain with gunned runs, the halo shows only around flagged runs.
- [x] 3.4 Extend the headless browser check, then run it against both builds. Verify:
  - **with data:**
    - a gunned run's popup and a domain's statistics show the wording above;
    - the halo layer has features only for flagged runs;
    - unticking hides it and writes `sm=0`, and loading a link with `sm=0` opens unticked;
  - **without data:** no snowmaking wording and no checkbox appear;
  - the existing checks still pass.

## 4. Pipeline

- [x] 4.1 In `.github/workflows/snow-aspect.yml`:
  - rename the workflow "Quarterly data refresh";
  - add a `cannons` job that runs `snow_cannons.py`, creates the `snow-cannons-latest` release if it's missing (`--latest=false`), writes the count and date into the notes, uploads with `--clobber`, and triggers `deploy.yml`;
  - update the header comment.

  Verify: the YAML parses, and the aspect job is unchanged.
- [ ] 4.2 In `.github/workflows/deploy.yml`, add a step that downloads `snow-cannons-latest` into `data/`, or logs "No snow guns published: building without snowmaking". Add `snow_cannons.py` to the lint step in `test.yml`. Verify: CI passes on the pull request.

## 5. Records

- [x] 5.1 Write `docs/decisions/021-mapped-snowmaking.md`, Proposed. Include:
  - the sparse OpenSkiMap tag (1,541 of 230,617 runs);
  - the gun counts, and the under-mapping at two high resorts (guide counts against mapped counts);
  - the gap distribution and the bimodal coverage;
  - the observed runs from `docs/observations.md`;
  - the rejected alternatives from the design.

  Add it to the index in `docs/decisions/README.md`. Verify: the links resolve.
- [x] 5.2 Update `README.md`: the data sources, the quarterly workflow's second job, and the OpenStreetMap credit. Verify: it matches the workflow file.

## Workflow follow-up

- After merging, dispatch "Quarterly data refresh" on `main` once. Confirm the release has the points and the deploy log shows them used.
- Archive the change once it is live.

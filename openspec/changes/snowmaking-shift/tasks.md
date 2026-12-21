# Tasks

Prerequisite: `snowmaking-shift-adr` is merged, bringing `snowmaking_shift.py`, `snowmaking_shift.json` and decision 022.

## 1. Cold hours per domain

- [x] 1.1 Add to `tests/test_snowmaking_shift.py` first, and see the tests fail. Cover:
  - the window: the `WINTERS` (10) most recent complete seasons for each hemisphere, at a fixed "today";
  - the refetch rule: missing → fetch; recent and same altitude → reuse; seasons ending more than `STALE_YEARS` (3) before the latest complete season → fetch; median altitude moved more than `ALT_TOL_M` (100) → fetch;
  - the order: new domains before stale ones;
  - only domains with `smk` > 0 selected;
  - a stubbed fetch that raises a 429 HTTPError part-way: the earlier domains are kept, the output is written, and there's no exception;
  - a domain with no complete season is left out.

  Use no network: stub `fetch_hourly`.
- [x] 1.2 Implement `snowmaking_shift.py --domains OUT [--stats URL_OR_PATH] [--previous PATH]`, with `WINTERS` = 10, `STALE_YEARS` = 3, `ALT_TOL_M` = 100. It writes `snow_coldhours.json` in the shape given in design.md, decision 2, via a `.part` file then replace, and logs "N of M domains remaining". Verify: the 1.1 tests pass, and `ruff check snowmaking_shift.py` is clean.
- [x] 1.3 Run it once for real on the live stats, against a path in the scratchpad. Verify:
  - it selects about 190 domains;
  - the first few hours fall within 500–3,500;
  - a stop on the rate limit leaves a valid partial file.

## 2. S in the build

- [x] 2.1 Write `tests/test_build_snowmaking_shift.py` first, and see it fail. Cover:
  - `ss` = `s_for(hours)`, clamped at `hours_min`;
  - no `ss` without hours, or with `smk` = 0;
  - `hist_sm` moves only the flagged-run km, S higher, with the total km unchanged;
  - `hist_eq_sm` is shifted by both A and S;
  - the `gh_sm` grade totals match `hist_sm`;
  - no `snowmaking.shift` block when nothing is loaded.
- [x] 2.2 Implement it in `build_stats.py` as in design.md, decision 4:
  - load `data/snow_coldhours.json` when present;
  - import `s_for` from `snowmaking_shift`;
  - split flagged and other bins, then shift with `shift_bins(…, -ss)`;
  - write `ss`, `hist_sm`, `gh_sm`, `hist_eq_sm` and `gh_eq_sm` only for domains with `ss`;
  - add top-level `snowmaking.shift`.

  Verify: the 2.1 tests and the full suite (`uv run pytest`) pass.
- [ ] 2.3 Build locally with and without the 1.3 file in `data/`. Verify:
  - **without:** the output is byte-identical to before for the domain fields;
  - **with:** about 190 domains have `ss` in 500–1,280, and the file grows by under 10%.

## 3. The page

- [x] 3.1 In `index.html`, make the existing `#sm` checkbox unticked by default. The URL carries `sm=1` only when on; at load, only `sm=1` ticks it, so `sm=0` still means off. Redraw the statistics, ranking, map, profile and histogram on change. Verify in the browser: the default is unticked with no outlines; a shared link round-trips `sm=1`; an `sm=0` link opens unticked.
- [x] 3.2 Subtract S in `shiftOf` for flagged runs when ticked (`selectedS()`, cached like `selectedA()`). Verify, on a gunned domain:
  - a flagged run below the line stops fading, and its profile agrees;
  - unflagged runs and piste areas don't change.
- [x] 3.3 Make `histOf`/`ghOf` pick the `_sm` variants when ticked and `a.ss` is set, so the ranking, grade filters and histogram all follow. Title the histogram "counting snowmaking"; a domain with flagged runs but no `ss` gets the note "Snowmaking not counted for this domain yet". Verify:
  - ticked, with the snow line moved, a run fades on the map exactly when the statistics count it below the line;
  - a gunned domain's ranked figure rises by its flagged km newly above the line;
  - with aspect also ticked, the `hist_eq_sm` variant is used.
- [x] 3.4 Add the run popup line "Kept open by snowmaking in most winters, if the guns run (S ≈ N m)" for flagged runs when ticked. Add an About paragraph on S: the most snowmaking can do with enough capacity; runs with no guns mapped gain nothing, so domains with patchy mapping rank lower than they should when ticked. It credits Spandre et al. 2019, Open-Meteo.com (CC BY 4.0) and Copernicus ERA5-Land. Amend the mapped-snowmaking paragraph to say the snow line counts snowmaking only when the box is ticked, and leave the S paragraph out when no domain has S. Verify by reading both states in the browser.
- [x] 3.5 Render the before-and-after maps (with the page itself in headless Edge: `mapdiff.mjs` only draws the busyness overlay) for three gunned domains: low, middle and high cold hours. Verify: the only changed runs are flagged ones.

## 4. Daily job and deploy

- [ ] 4.1 Add `.github/workflows/snow-coldhours.yml` (daily cron and `workflow_dispatch`) with a `coldhours` job, with a header comment in the style of the others; cap runs at `MAX_FETCH` (15) and stop at the first 429 (a test covers the cap):
  - download the previous file from `snow-coldhours-latest`, or start empty;
  - run `snowmaking_shift.py --domains`;
  - publish and trigger `deploy.yml` only if `jq -S .domains` changed;
  - the release notes give the domain count, the remaining count, and Open-Meteo's CC BY 4.0 credit;
  - `timeout-minutes: 20`.

  Verify: after merging, a `workflow_dispatch` run on `main` fetches at most 15 domains and publishes the release.
- [ ] 4.2 In `deploy.yml`, add the step "Use the latest cold hours", which runs `gh release download snow-coldhours-latest -p snow_coldhours.json -D data --clobber`, or logs "No cold hours published: building without the snowmaking shift". Verify: one deploy run without the release and one with it both succeed, and the live site's About box shows the S paragraph only in the second.
- [ ] 4.3 Seed the release with a local run's file, then let the daily job run until it logs "0 … remaining". Verify: the live stats have `ss` on every domain with `smk` > 0 that has a complete season.

## 5. Records

- [ ] 5.1 Mark decision 022 "Accepted" (item 3 already says one checkbox, counted in the rankings: commit fddfcbe), with the deploy date, and update `docs/decisions/README.md`. Add "cold hours" and "snowmaking shift (S)" to `GLOSSARY.md` if they're missing. Verify: the links resolve.

## Workflow follow-up

- Archive the change once deployed and the before-and-after maps are reviewed, which syncs `snowmaking-shift` and the `mapped-snowmaking` delta into `openspec/specs/`.

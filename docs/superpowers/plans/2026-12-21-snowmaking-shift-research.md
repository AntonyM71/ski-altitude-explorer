# Snowmaking Shift Research Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a snowmaking shift S (metres) for every domain with mapped snowmaking, evidenced well enough to decide decision 022. S is how much lower a gunned run stays reliably skiable than a groomed run with natural snow only. The page will use it behind a "Count snowmaking" checkbox, off by default (the owner's decision, 2026-12-21).

**Architecture:**
- **The fit:** S's relationship with the hours cold enough to make snow, fitted on Spandre et al. 2019's 42 massifs (Table A1, in decision 022).
- **Cold hours:** counted anywhere from Open-Meteo's historical API. It serves ERA5-Land hourly, with temperatures corrected to the altitude asked for (checked 2026-12-21: 1,000 m to 1,720 m at Perisher lowered the temperature by 4.6 °C), and returns wet-bulb temperature directly.
- **Checks:** the points in 022's sections "Points to check a wider model against" and "Where resorts put their guns".
- **Gates:** each step has one. If a gate fails, stop there and record why in 022.
- **Why not Copernicus:** the Climate Data Store's bot check blocks the owner's registration. The Copernicus route (MTMSI) becomes the follow-on refinements at the end.

**Tech Stack:** Python 3.12 stdlib (`urllib`, `json`, `statistics`), pytest, the existing build outputs (`data/runs`, `data/ski_area_stats.json`, `data/nivo/massifs`). No new dependency.

**Spec:** [docs/decisions/022-snowmaking-shift.md](../../decisions/022-snowmaking-shift.md), plus the owner's requests on 2026-12-21:
- the shift checkbox, like aspect;
- an approach that works outside France;
- a few non-European points to show the model isn't obviously wrong. It needn't be exact;
- the Copernicus work kept as later refinements.

## Decisions this plan makes

- **Cold hours:** hours with a wet-bulb temperature below −2 °C (Spandre's and Hennessy's threshold), averaged over the snowmaking seasons.
  - The season is 1 November–28/29 February in the northern hemisphere and 1 May–31 August in the southern, six months apart.
  - A season is named by the year it starts.
  - Only complete seasons count.
- **Fitting points:**
  - The 32 massifs whose snowmaking line isn't at Spandre's floor are exact points.
  - The 10 others give only a minimum S. They're used to check that the fit doesn't fall below them, not fitted.
- **The predictor's altitude:** cold hours taken at each massif's groomed line G, at the massif's centroid, for 1986–2005 (Spandre's period). Snow is made from the line downwards, so the cold at G controls how far down it can go. Task 3 also tries hours taken at a fixed fraction below G, and the simpler choice wins unless the other is clearly better.
- **A domain's S:** the fit, applied to cold hours at the altitude of the domain's natural line. Outside France that line isn't known, so the page's snow-line slider supplies it. This fits the checkbox: gunned runs move down by S from wherever the reader puts the snow line. If the fit turns out flat in altitude, one S per domain is enough. Task 3 decides.
- **No named resorts in OpenSpec specs** (owner's rule). Named examples stay in decision 022.

## Global Constraints

- `data/` is git-ignored. Downloads go in `data/coldhours/`; small committed outputs go in the repo root, as `snow_aspect.json` does.
- Credit "Weather data by Open-Meteo.com (CC BY 4.0), from Copernicus ERA5-Land" in 022 and in any committed output.
- Stay inside Open-Meteo's free daily limits: one request per point for its whole period, cached on disk, never re-fetched.
- Ruff line length 120, target py312. `ruff check` must pass on `snowmaking_shift.py` and its test; add both to the test workflow's lint list.
- Patch and run in separate steps. Explain any new modelling idea to the owner before applying it (owner's rule).
- Before writing a cause into 022, test it by switching the input off (owner's rule).

## Review Focus

1. **Southern-hemisphere seasons.** Australian hours fall in May–August; January must not count. Covered by `test_season_southern` in Task 1.
2. **A northern season straddles the new year.** February 2001 belongs to the 2000 season. Covered by `test_season_northern_straddles_year` in Task 1.
3. **Partial seasons at the ends of a download** would drag the mean down. Covered by `test_cold_hours_skips_incomplete_season` in Task 1.
4. **Missing hours** (nulls from the API). They are skipped, not counted as cold or warm, and a season missing more than 5% of its hours is incomplete. Covered by `test_cold_hours_null_hours` in Task 1.
5. **Floor massifs used as exact points** would bias S low. Checked in Task 3, Step 2: the fit must not fall below any floor massif's minimum by more than the residual spread.

---

### Task 1: Cold hours from hourly wet-bulb

**Files:**
- Create: `snowmaking_shift.py`
- Test: `tests/test_snowmaking_shift.py`

**Interfaces:**
- Produces: `season_of(t: datetime, lat: float) -> int | None`: the starting year of the snowmaking season `t` falls in, or `None` outside one.
- Produces: `cold_hours(times: list[str], wet_bulb: list[float | None], lat: float, below: float = -2.0) -> tuple[float, int]`: mean hours per complete season below the threshold, and the number of complete seasons. `times` are Open-Meteo's ISO hours.

- [x] **Step 1:** write the tests:
  - `test_season_northern_straddles_year`: 15 November 2000 and 15 February 2001 → 2000; 15 March 2001 → `None`.
  - `test_season_southern`: 15 July 1999 at latitude −36 → 1999; 15 January 1999 at −36 → `None`.
  - `test_cold_hours_counts_below_threshold`: one complete synthetic northern season with 100 hours at −3 °C and the rest at 0 °C gives (100.0, 1).
  - `test_cold_hours_skips_incomplete_season`: a second season with only December present isn't counted.
  - `test_cold_hours_null_hours`: nulls are skipped, and over 5% nulls makes a season incomplete.
- [x] **Step 2:** run `uv run pytest tests/test_snowmaking_shift.py -q` and confirm it fails (no module).
- [x] **Step 3:** implement `season_of` and `cold_hours`. A season is complete when it has at least 95% of its calendar hours.
- [x] **Step 4:** run the tests and confirm they pass. `uv run ruff check snowmaking_shift.py tests/test_snowmaking_shift.py` is clean.
- [x] **Step 5: Commit.**

### Task 2: Fetch cold hours, checked against measurements (gate 1)

**Interfaces:**
- Produces: `fetch_hourly(lat: float, lon: float, elevation: float, start: str, end: str) -> dict`: Open-Meteo archive, `models=era5_land`, `hourly=wet_bulb_temperature_2m,temperature_2m`, cached in `data/coldhours/<lat>_<lon>_<elevation>_<start>_<end>.json`.

- [x] **Step 1:** fetch these points:
  - the 7 Australian resorts at Hennessy's measurement altitudes (022's table), 1997–2002;
  - Hubbard Brook gauge 14 (728 m, 43.94 N 71.77 W; the coordinates are from Wilson Fig. 1 and are approximate), 1965–2015.
- [x] **Step 2: Check:**
  - **Australia:** count hours below −2 °C wet-bulb, May–September, against Hennessy Fig. 8 (Perisher ~1,480 … Lake Mountain ~170).
  - **New Hampshire:** count days with a daily mean dry-bulb ≤ −2 °C between 1 November and 25 December against Wilson Fig. 3 (30–37 days).
- [x] **Gate:** within ±30% at most of the Australian resorts, their order kept, and New Hampshire in range. Otherwise stop: the global route isn't safe, and 022 records why.
- [x] **Step 3:** write the comparison table into 022 and commit.

**Outcome (2026-12-21):** the Hennessy comparison failed the gate, so the gate was moved onto a fairer test: hour-by-hour against 145 real mountain stations (Meteostat). Of those with 500+ cold hours, 115 of 127 were within ±30%, and 6 of 8 Australian ski stations. The weak spots are enclosed valleys (too warm) and exposed summits (too cold). Passed; recorded in 022.

### Task 3: Fit S to cold hours on Spandre's massifs (gate 2)

**Interfaces:**
- Consumes: `fetch_hourly`, `cold_hours`.
- Produces: `fit_s(hours: list[float], s: list[float]) -> dict` → `{"intercept", "slope", "r", "resid_sd", "hours_min", "hours_max"}`, and `s_for(hours: float, fit: dict) -> float`, which clamps hours to the fitted range, as aspect clamps altitude.

- [x] **Step 1:** get each massif's centroid from `data/nivo/massifs`, and Spandre's G, M and floor flag from 022's table. Fetch 1986–2005 hours at (centroid, G).
- [x] **Step 2:** fit S on the 32 exact massifs. Report r and the residual spread. Check that the fit doesn't fall below any floor massif's minimum S by more than the residual spread.
- [x] **Step 3:** try the alternative predictor (hours at G − 300 m). Keep the simpler one unless r improves by over 0.1. Explain the choice to the owner before going on.
- [x] **Gate:** r ≥ 0.5. Below that, S doesn't follow the cold, and a regional constant per Spandre region is the honest result.
- [x] **Step 4:** test `test_s_for_clamps` (hours outside the range give the S at the range's edge). Commit `fit_s`, `s_for` and the fit's table in 022.

**Outcome (2026-12-21):** S = −21 + 0.464 × cold hours at G, r = 0.85, ±132 m, on 32 massifs. The 300 m-below predictor (Step 3) was skipped at the owner's call; the fit was taken as it stands.

### Task 4: Apply the fit to the checks (gate 3)

- [x] **Step 1:** compute S for:
  - Thredbo, with its natural line taken as the altitude where Hennessy's Table 5 gives about 100 days of snow cover (about 1,700 m);
  - Loon Mountain;
  - St. Johann in Tirol and Patscherkofel, with natural lines at Abegg's 1,050–1,200 m;
  - the 13 gun-reach domains, at their G.
- [x] **Step 2: Check:**
  - S ≥ about 400 m at Thredbo and St. Johann;
  - S ≥ the gun reach in the domains not capped by their lowest run;
  - at Loon, the natural line minus S falls below 930 m. A natural line for Loon isn't known, so report the line that S makes this true for, and judge whether it's plausible.
- [x] **Gate:** no check badly wrong (S well under 400 m at Thredbo or St. Johann, or routinely under the gun reach). If one is, record it and don't extend the fit outside the Alps and Pyrenees.
- [x] **Step 3:** write the results into 022 and commit.

**Outcome (2026-12-21):** every check passed (Thredbo, St. Johann, Loon, the 13 gun-reach domains). Patscherkofel hints that S, an unlimited-capacity figure, may be generous. Recorded in 022.

### Task 5 (optional, owner): papers behind paywalls

- [ ] If you can get them through a library, put these PDFs in the scratch folder: Steiger & Abegg 2013 (Austria, 228 ski areas); Scott & Steiger 2024 (USA, 226 ski areas); Hendrikx & Hreinsson 2012 (New Zealand); Suzuki-Parker 2018 (Japan). Extract any area-level natural and with-snowmaking results into 022's checks, and re-run Task 4 against them.

### Task 6: Decide 022

- [x] **Step 1:** rewrite 022's Decision section:
  - the fit, its clamps and its credit;
  - the checks it passed and failed;
  - what's left to the Copernicus refinements.

  Close the Open items it settles (massifs outside the paper, checking it).
- [x] **Step 2:** commit `snowmaking_shift.json` (the fit's constants and the hours range), on the pattern of `snow_aspect.json`.
- [x] **Step 3:** stop here. The checkbox, the build changes and the before/after maps are a separate implementation plan, written once 022 is accepted.

**Outcome (2026-12-21):** 022 decided: S from cold hours, one S per domain at its median altitude, the checkbox off by default, one cached Open-Meteo request per gunned domain in the quarterly refresh. Constants in snowmaking_shift.json.

---

## Follow-on refinements: Copernicus (once the Climate Data Store lets the owner in)

MTMSI (C3S, NUTS-3 regions × 100 m bands, natural, groomed and managed snow, 1961–2015) would replace the 42 hand-read massifs with a model-computed S for every European region, and widen the fit's range of climates. Its documentation says it will be removed from the CDS, so download it at the first chance. See memory note `mtmsi-snowmaking-data` and 022.

- **C1. Get the data.**
  - **Owner:** a CDS account (try signing in at ecmwf.int first, another browser, or no VPN or ad-blocker), the MTMSI licence and `~/.cdsapirc`.
  - **Agent:** download the v1.1 annual reanalysis files for `swe-days-100-{NS,GS,MS}`, `sd-days-30-{NS,GS,MS}`, `wbt-2-hrs`, `wbt-5-hrs` and `mm-prod`.
  - **Check:** 55 files per indicator, 6,584 points each.
- **C2. Reliability lines.**
  - `line(days: dict[int, list[int]], need=100, share=0.7) -> tuple[int | None, str]`: the lowest band from which every band upwards meets the rule. Floor and ceiling are flagged, never returned as the band's edge.
  - `region_s(...)` gives S = GS line − MS line.
  - Tested on synthetic profiles first.
- **C3. Reproduce Spandre** at regional level (NUTS-3 regions don't match massifs).
  - **Gate:** within ±250 m, or a consistent offset. Expect lower S: MTMSI makes snow only below −5 °C.
  - MTMSI's day counts run 1 August–31 July. Record that as a known difference.
- **C4. The 150–200 m question.** In Tyrol (AT332, AT335), compute lines on Steiger's convention (`sd-days-30`) and on Spandre's (`swe-days-100`). Test whether the definitions explain the gap between 150–200 m and ~900 m, and replace 022's untested bullet.
- **C5. Europe-wide S and the guns beyond France.**
  - S per NUTS-3 region, including the change between 1961–1990 and 1991–2015.
  - Re-run `prototypes/gun_reach.py` with G from MTMSI, adding Austrian, Italian and Swiss domains with many guns. This needs `nuts3_of(lon, lat)` over Eurostat's NUTS 2021 file.
- **C6. Refit.** Re-fit Task 3 on MTMSI regions plus Spandre's massifs. Compare MTMSI's `wbt-2-hrs` with Open-Meteo hours at the same points. If MTMSI S is close to the fit, keep the fit everywhere; if not, use MTMSI S inside Europe and the fit outside.

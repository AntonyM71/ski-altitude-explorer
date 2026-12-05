# Aspect-Adjusted Snow Line Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An "Adjust for aspect" checkbox, on by default, that makes the snow line count each piste at its north-face equivalent altitude: the stats, the ranking, the piste map's fading, the run profile and the histogram, which gets its own title. Alongside it, a pipeline that re-fits the constants from Météo-France's snow model a few times a year.

**Architecture:**
- **Shift:** a piste's shift is A × f.
  - f = (1 − cos aspect) ÷ 2 runs from 0 (north-facing) to 1 (south-facing), and comes from the run's line.
  - A is the domain's strength of the aspect effect: A = intercept + slope × the domain's median altitude, with the altitude held to the range the fit covers.
- **Build:** `build_stats.py` stores f per run. After it knows each domain's median altitude, it shifts each run's altitude bins down by f × A to make `hist_eq` and `gh_eq`, and writes A per domain (`aa`) and f per run (`f`).
- **Page:** `index.html` swaps `hist`/`gh` for `hist_eq`/`gh_eq` when the box is ticked, and moves each run's snow line up by `r.f × a.aa` on the map and in the profile.
- **Constants:** the intercept, slope and altitude range come from a committed `snow_aspect.json`, written by `snow_aspect.py`. A quarterly workflow re-runs the fit and opens a pull request when they change.

**Tech Stack:** Python 3.12 (stdlib + pyproj/shapely already used), pytest, plain JS in `index.html` (no build step), GitHub Actions.

**Spec:** [docs/decisions/020-snow-by-aspect.md](../../decisions/020-snow-by-aspect.md), plus the owner's requests on 2026-12-05:
- the checkbox, on by default;
- the adjusted histogram, with a fitting title;
- a re-fit pipeline that runs a few times a year;
- A based on the domain's median altitude, not on latitude.

## Decisions this plan makes

- **A depends on altitude, not latitude** (the owner's decision).
  - Per-massif A, fitted as in 020, is regressed on the middle of each massif's altitude span: (lowest + highest point) ÷ 2, from Météo-France's massif list.
  - The fit uses the Alps (massifs 1–23) and the Pyrenees (64–75), minus Andorra (71), which has no lowest point in the list.
  - On 2026-12-05 that gave r = 0.68 and about +18 m of A per 100 m of altitude, so A ≈ 45 + 0.18 × altitude.
  - A domain's A uses its **median piste altitude** (`median_alt`), clamped to the fitted massifs' range of mid-span altitudes (about 1,055–2,676 m). That limits A to about 235–530 m and never extrapolates.
  - **Mid-span versus resort median, checked on 2026-12-05.** 74 French ski areas (32 massifs) were hand-assigned to their Météo-France massif, leaving out areas on massif borders.
    - Against each area's own median altitude, A = 18 + 0.195 × median, with r = 0.51. That is almost the same line as the mid-span fit (45 + 0.18 × mid).
    - Applied to those areas, the mid-span formula's mean error is −1 m, and its typical error is 84 m. A formula fitted on the areas themselves does no better (0 m and 84 m).
    - So the plan fits on mid-spans, which keeps the pipeline free of a hand-kept area-to-massif table. Record this in 020, Task 5.
- **The southern hemisphere** measures aspect from south (f = (1 − cos(aspect − 180°)) ÷ 2 when the run's latitude is below 0). This sets which way is shady, not how strong the effect is.
- **f's sources:**
  - A run's f comes from the bearing of the vector sum of its descending segments.
  - With no descending segments (flat, or no usable elevations), f = 0.5, the mean over all aspects.
  - A piste area's f comes from the bearing from its highest outline vertex to its lowest.
- **Shifting bins:** a band's metres move down by s and are split between the two bands they then straddle, in proportion. This is exact for evenly spread metres within a band, and avoids storing segments.
- **Fit window:** the five most recent complete winters, where a winter is December of year Y−1 to April of Y, complete once 1 May of Y has passed. Slope 20°, snow line at 30 cm, as in 020.
- **Branch:** `aspect-snow-line`, taken from `busyness-lift-capacity`, which carries decision 020's docs and the `data/nivo` download. Rebase on `main` once that branch merges.

## Global Constraints

- `data/` is git-ignored, so `snow_aspect.json` lives in the repo root and is committed.
- The data's licence and credit: Licence Ouverte 2.0, credited "Météo-France". Name it in the About box and `snow_aspect.json`.
- Shared links keep working: no `aspect` parameter means on, and `aspect=0` means off. The existing defaults stay out of the URL.
- Ruff line length 120, target py312, and `ruff check` must pass on every Python file the test workflow lints.
- Copy rule: the page says "Adjust for aspect", avoids jargon, and the About box explains it.

## Review Focus

1. **Domains outside the fitted altitude range** (low Scandinavian or Scottish areas, high Andean ones): A must clamp, not extrapolate below 0 or above about 530 m. Covered by `test_a_for_clamps` in Task 2.
2. **Southern-hemisphere domains:** a south-facing run must get f ≈ 0, and a north-facing one f ≈ 1. Covered by `test_fraction_southern_hemisphere` in Task 2.
3. **Runs with no usable descent** (flat cat-tracks, runs whose elevations are all null): f = 0.5, and no NaN anywhere in `hist_eq`. Covered by `test_run_fraction_flat` and `test_run_fraction_no_elevations` in Task 2.
4. **A sub-area and its linked domain have different medians, so different A.** Val Thorens's own page and Les Trois Vallées' page can shift the same run differently. That is intended, but the map must use the A of the domain being shown. Checked in Task 4, Step 6.
5. **Grade filters with the box ticked:** the left column and "By grade" must use `gh_eq`, or the totals disagree with the "Total" view. Checked in Task 4, Step 6.

The refit's failure on missing data (Task 1, `test_fit_refuses_too_few_winters`) is covered in its own task.

---

### Task 1: The fit pipeline and its committed constants

**Files:**
- Create: `snow_aspect.py` (replaces `prototypes/snow_aspect.py`, which is deleted)
- Create: `snow_aspect.json`
- Modify: `prototypes/snow_aspect_runs.py` (A for a domain from `snow_aspect.json` via the same formula, passed the domain's median altitude as an argument)
- Modify: `.github/workflows/test.yml` (`ruff check busyness tests snow_aspect.py build_stats.py`)
- Test: `tests/test_snow_aspect.py`

**Interfaces:**
- Produces:
  - `MASSIFS: dict[int, tuple[str, int | None, int]]`, holding the number, name, lowest and highest point. Hard-code it from Météo-France's list (`descriptif_massifs`, 2025-06-25) for massifs 1–23 and 64–75, with Andorra's lowest point as `None`.
  - `snow_line(profile: dict[int, float], thr_cm: float = 30) -> float | None`
  - `fit_a(shifts: dict[int, float]) -> float`, the per-massif cosine fit as in 020.
  - `fit_line(points: list[tuple[float, float]]) -> tuple[float, float, float]`, returning intercept, slope and r by least squares.
  - `winters(today: date, n: int = 5) -> list[int]`, the winter end-years.
  - `main(argv: list[str] | None = None) -> int`
- Produces the file `snow_aspect.json`: `{"intercept": float, "slope": float, "r": float, "alt_min": int, "alt_max": int, "fitted": "YYYY-MM-DD", "winters": [int], "slope_deg": 20, "threshold_cm": 30, "massifs": {"<name>": {"A": int, "mid": int}}, "source": str}`.
  - `intercept` is rounded to 1 m and `slope` to 0.001.
  - `alt_min` and `alt_max` are the lowest and highest `mid` among the fitted massifs.

- [ ] **Step 1: Write the failing tests** in `tests/test_snow_aspect.py`:

```python
def test_snow_line_interpolates():
    assert snow_line({1200: 0, 1500: 20, 1800: 40, 2100: 80}) == 1650

def test_snow_line_none_when_top_band_bare():
    assert snow_line({1500: 50, 1800: 10}) is None

def test_fit_a_recovers_a_cosine():
    shifts = {asp: 400 * (1 - math.cos(math.radians(asp))) / 2 for asp in range(45, 360, 45)}
    assert fit_a(shifts) == pytest.approx(400)

def test_fit_line_exact():
    a, b, r = fit_line([(1000, 200), (2000, 400), (1500, 300)])
    assert (a, b, r) == pytest.approx((0, 0.2, 1))

def test_winters_only_complete_ones():
    assert winters(date(2026, 12, 5)) == [2022, 2023, 2024, 2025, 2026]
    assert winters(date(2026, 4, 30)) == [2021, 2022, 2023, 2024, 2025]

def test_fit_refuses_too_few_winters(tmp_path):
    (tmp_path / "n2026.csv.gz").write_bytes(gzip.compress(b"num_massif;dat;altitude;exposition;pente;neigetot;equivalent_eau;ecoulement\n"))
    out = tmp_path / "snow_aspect.json"
    out.write_text('{"slope": 0.18}')
    assert main(["--data", str(tmp_path), "--out", str(out), "--no-download"]) == 1
    assert out.read_text() == '{"slope": 0.18}'
```

- [ ] **Step 2: Run the tests to check they fail**

Run: `uv run --group dev pytest tests/test_snow_aspect.py -q`
Expected: FAIL, `ModuleNotFoundError: snow_aspect`

- [ ] **Step 3: Implement `snow_aspect.py`**
  - Move `snow_line` and the fit from `prototypes/snow_aspect.py`.
  - A massif needs at least 30 paired days for each aspect.
  - **`main`:**
    - Downloads `https://meteofrance.s3.sbg.io.cloud.ovh.net/data/REF_CC/NIVO/donnees_nivologiques_<Y>.csv.gz` for the years the winters need, into `data/nivo/`. It uses `urllib.request` with User-Agent `ski-altitude-explorer`, and re-downloads only the current year's file.
    - Streams the rows with `gzip` and fits A per massif, then fits the line of A on mid-span altitude.
    - Requires at least 3 winters with data and at least 20 fitted massifs. Otherwise it prints why and returns 1, without writing.
    - Prints each massif's A and mid-span, then the old and new intercept, slope and r.
  - **Flags:** `--data` (default `data/nivo`), `--out` (default `snow_aspect.json`), and `--no-download`.

- [ ] **Step 4: Run the tests to check they pass**

Run: `uv run --group dev pytest tests/test_snow_aspect.py -q`
Expected: 6 passed

- [ ] **Step 5: Run the real fit**

Run: `uv run python snow_aspect.py`
Expected: slope 0.15–0.21, intercept 0–100, r 0.6–0.75, `alt_min` about 1,055, and `alt_max` about 2,676. The values are from 2026-12-05, and the window differs slightly.

- [ ] **Step 6: Commit**

```bash
git rm prototypes/snow_aspect.py
git add snow_aspect.py snow_aspect.json tests/test_snow_aspect.py prototypes/snow_aspect_runs.py .github/workflows/test.yml
git commit -m "Fit the aspect shift against altitude from Météo-France's snow model"
```

---

### Task 2: Aspect fractions, per-domain A and equivalent-altitude histograms in the build

**Files:**
- Modify: `build_stats.py`:
  - constants, lines 21–41: add `ASPECT = json.loads((ROOT / "snow_aspect.json").read_text())`. A missing file raises, which is intended.
  - the run loop, lines 214–228
  - `area_pistes`, lines 412–452
  - the aggregation, lines 249–253
  - the per-area output, lines 297–324
  - `linked_domain`, lines 536–585
  - the top-level output
- Test: `tests/test_build_aspect.py`

**Interfaces:**
- Consumes: `snow_aspect.json`'s `intercept`, `slope`, `alt_min`, `alt_max` and `fitted` (Task 1).
- Produces:
  - `aspect_fraction(dx: float, dy: float, lat: float) -> float` returns 0..1, where (dx, dy) is the downhill vector in metres east and north; it returns 0.5 when both are 0.
  - `run_fraction(lines: list[list[list]]) -> float`, from a run's raw coordinate lines.
  - `area_fraction(rings) -> float`
  - `a_for(median_alt: float, cfg: dict) -> float`, which is `cfg["intercept"] + cfg["slope"] * clamp(median_alt, cfg["alt_min"], cfg["alt_max"])`.
  - `shift_bins(bins: Counter, s: float) -> Counter`
  - `run_info` tuples gain f as the 7th element: `(areas, grade, bins, lo, hi, json, f)`. Update every unpacking site, including `linked_domain`.
- In `ski_area_stats.json`:
  - per area: `aa` (int, its A), `hist_eq`, `gh_eq` (same shape and rounding as `hist`, `gh`) and `median_eq` (int);
  - top level: `"aspect": {"intercept", "slope", "alt_min", "alt_max", "fitted"}`.
- In `data/runs/<id>.json`: each run and area-only piste gains `"f"` (3 decimals).

- [ ] **Step 1: Write the failing tests** in `tests/test_build_aspect.py`:

```python
CFG = {"intercept": 45, "slope": 0.18, "alt_min": 1055, "alt_max": 2676}

def test_fraction_by_aspect():
    assert aspect_fraction(0, 1, 45) == pytest.approx(0)      # downhill to the north: a north face
    assert aspect_fraction(1, 0, 45) == pytest.approx(0.5)    # east
    assert aspect_fraction(0, -1, 45) == pytest.approx(1)     # south

def test_fraction_southern_hemisphere():
    assert aspect_fraction(0, -1, -43) == pytest.approx(0)
    assert aspect_fraction(0, 1, -43) == pytest.approx(1)

def test_run_fraction_flat():
    assert run_fraction([[[6.0, 45.0, 2000], [6.001, 45.0, 2000]]]) == 0.5

def test_run_fraction_no_elevations():
    assert run_fraction([[[6.0, 45.0, None], [6.0, 44.999, None]]]) == 0.5

def test_run_fraction_south_facing_run():
    assert run_fraction([[[6.0, 45.001, 2100], [6.0, 45.0, 2000]]]) == pytest.approx(1)

def test_area_fraction_high_to_low():
    assert area_fraction([[[6.0, 45.001, 2100], [6.001, 45.0005, 2050], [6.0, 45.0, 2000]]]) == pytest.approx(1)

def test_a_for_clamps():
    assert a_for(2000, CFG) == pytest.approx(405)
    assert a_for(300, CFG) == pytest.approx(45 + 0.18 * 1055)
    assert a_for(3500, CFG) == pytest.approx(45 + 0.18 * 2676)

def test_shift_bins():
    assert shift_bins(Counter({2000: 100}), 0) == Counter({2000: 100})
    assert shift_bins(Counter({2000: 100}), 50) == Counter({1900: 50, 2000: 50})
    assert shift_bins(Counter({2000: 100}), 100) == Counter({1900: 100})
    assert sum(shift_bins(Counter({2000: 70, 2100: 30}), 237).values()) == pytest.approx(100)
```

- [ ] **Step 2: Run the tests to check they fail**

Run: `uv run --group dev pytest tests/test_build_aspect.py -q`
Expected: FAIL, `ImportError: cannot import name 'aspect_fraction'`

- [ ] **Step 3: Implement the functions, and wire them in.**
  - `run_fraction` sums dx and dy over the segments where z falls, converting degrees to metres as in `prototypes/snow_aspect_runs.py`, and takes `lat` from the first coordinate.
  - The run loop stores `f` in `run_info` and `run_json`. `area_pistes` stores it in its yield and `area_json`.
  - After the existing aggregation, a second pass over `run_info` gives each area `bins_eq[a]` and `grade_bins_eq[a][grade]`, via `shift_bins(run_bins, f * A[a])`. Here `A[a] = a_for(weighted_median(hist_a, total_a), ASPECT)`.
  - `linked_domain` does the same with its own median.
  - `median_eq` is `weighted_median` over `hist_eq`.

- [ ] **Step 4: Run the tests to check they pass**

Run: `uv run --group dev pytest tests/test_build_aspect.py -q`
Expected: 8 passed

- [ ] **Step 5: Rebuild, and check totals and size**

Run: `uv run python build_stats.py`, then:

```bash
node -e "const d=require('./data/ski_area_stats.json');const s=h=>Object.values(h).reduce((p,v)=>p+v,0);for(const n of ['Les Trois Vallées','Val Thorens'])for(const a of d.areas.filter(x=>x.name===n))console.log(n,a.median_alt,a.aa,s(a.hist).toFixed(1),s(a.hist_eq).toFixed(1),a.median_eq);console.log(d.aspect)"
```

Expected:
- Each domain's `aa` = intercept + slope × median, within the clamp.
- The `hist` and `hist_eq` totals agree to within 0.5 km.
- `median_eq` is 100–300 m below `median_alt`.
- Val Thorens's `aa` is larger than Les Trois Vallées' (higher median).
- `ls -l data/ski_area_stats.json` is under 6 MB (was about 2.4 MB). If it's larger, drop bands under 5 m from `hist_eq` as `gh` does, and re-check.

- [ ] **Step 6: Commit**

```bash
git add build_stats.py tests/test_build_aspect.py
git commit -m "Build equivalent-altitude histograms with A from each domain's median altitude"
```

---

### Task 3: The re-fit workflow

**Files:**
- Create: `.github/workflows/snow-aspect.yml`

**Interfaces:**
- Consumes: `uv run python snow_aspect.py` (Task 1), which exits 1 on too little data.
- Produces: a pull request on branch `snow-aspect-refit-<YYYY-MM-DD>` when `intercept`, `slope`, `alt_min` or `alt_max` change. Merging it pushes to `main`, and the deploy workflow rebuilds with the new constants.

- [ ] **Step 1: Write the workflow.**
  - **Triggers:** `schedule: cron "23 5 1 1,4,6,10 *"` (1 January, April, June and October) and `workflow_dispatch`.
  - **Permissions:** `contents: write`, `pull-requests: write`.
  - **Steps:**
    - checkout, setup-uv, then `uv run python snow_aspect.py`;
    - compare `jq -c '{intercept,slope,alt_min,alt_max}'` of the new file against `git show HEAD:snow_aspect.json`;
    - only if they differ: create the branch, commit, push, and run `gh pr create --title "Re-fit the aspect shift: A = <a> + <b> × altitude" --body "<the script's per-massif table and old → new constants>"`.
    - A change in `fitted` or the per-massif table alone opens no PR.
  - **Timeout:** 15 minutes.
  - Only the June run normally changes the constants, because the window holds complete winters only. The other three are cheap no-ops that pick up any revisions Météo-France makes to past data.

- [ ] **Step 2: Check it**

Run: `gh workflow run snow-aspect.yml --ref aspect-snow-line` once the branch is pushed, then `gh run watch`.
Expected: the job succeeds and opens no PR, because the constants are unchanged since Task 1.
- The PR step needs the repository setting "Allow GitHub Actions to create and approve pull requests". Ask the owner to switch it on; don't change settings.

- [ ] **Step 3: Commit**

```bash
git add .github/workflows/snow-aspect.yml
git commit -m "Re-fit the aspect shift quarterly, by pull request"
```

---

### Task 4: The checkbox, and the adjusted stats, map and histogram

**Files:**
- Modify: `index.html`:
  - the filter bar, after the snow line block, lines 420–424;
  - `current()`, lines 745–757;
  - `applyUrlState` and `writeUrl`, lines 800–840;
  - `drawDetail`, lines 1115–1200;
  - the run modal, around lines 1270–1302;
  - `runFeatures` and `areaFeatures`, lines 1638–1675;
  - the event wiring, line 614;
  - the About box, lines 550–560.

**Interfaces:**
- Consumes: per area `aa`, `hist_eq`, `gh_eq` and `median_eq`, top-level `aspect`, and per run and area `f` (Task 2).
- Produces:
  - `const aspectOn = () => $("#aspect").checked;`
  - `const histOf = a => aspectOn() ? a.hist_eq : a.hist;` and `const ghOf = a => aspectOn() ? a.gh_eq : a.gh;`. Every read of `a.hist` or `a.gh` that feeds km above the snow line or the histogram goes through these. The index's altitude strip (line 875) keeps raw `a.hist`.
  - `const shiftOf = (r, a) => aspectOn() ? (r.f ?? 0.5) * a.aa : 0;`, where `a` is the selected domain.

- [ ] **Step 1: Add the checkbox** after the snow line block:

```html
<label class="pill" title="Count each piste at the altitude where a north face would hold the same snow. The difference grows with the resort's altitude: from Météo-France's snow model."><input id="aspect" type="checkbox" checked> Adjust for aspect</label>
```

Add `"aspect"` to the ids wired to `render` on line 614.

- [ ] **Step 2: Route the stats through `histOf`/`ghOf`.**
  - Change `current()`'s two loops and `drawDetail`'s `above`, `zs`, `kMax`, bars, outline and tooltip.
  - With the box ticked, the histogram's median line uses `a.median_eq`, labelled `median ${fmt(a.median_eq)} m equivalent`.
  - The title card's median stays `a.median_alt`.

- [ ] **Step 3: Give the histogram its title.**
  - Give the `<b>` in `#histCard .phead` the id `histTitle`. In `drawDetail`, set it to `Piste km by north-face equivalent altitude` when ticked, or `Piste km by altitude` when not.
  - The total-view note, when ticked: ``Each piste counts where a north face would hold the same snow: south faces ${fmt(a.aa)} m lower here, east and west half that. Drag the orange line to move the snow line.``
  - Update the expand button's `aria-label` to match.

- [ ] **Step 4: Fade the map and profile by the adjusted line.**
  - `runFeatures(list, thr)` and `areaFeatures(list, thr)` gain a third parameter `a` (the selected domain).
  - Each run uses `const t = thr + shiftOf(r, a)` in place of `thr` for `s0`, `s1` and the crossing (`cross[2] = t`). Areas compare `r.lo` and `r.hi` with `t`.
  - Update their callers in `updateMap`.
  - The run modal draws its snow line at `thr + shiftOf(r, sel)`, labelled ``snow line ${fmt(t)} m on this face`` when the shift is over 0, and ``snow line ${fmt(thr)} m`` otherwise.

- [ ] **Step 5: Add the URL state and About text.**
  - `applyUrlState`: `if (p.get("aspect") === "0") $("#aspect").checked = false;`
  - `writeUrl`: `if (!aspectOn()) p.set("aspect", "0");`
  - In the About box, replace the paragraph at line 560 with: `With "Adjust for aspect" on (the default), the snow line is the snow line on north-facing slopes. Sunnier slopes hold snow less well: in Météo-France's snow model, a south face's snow line sits 230–530 m above a north face's, more in higher, drier ranges. Each piste is counted at the altitude a north face would need for the same snow, using the resort's median altitude to set how strong the effect is. It still doesn't account for glaciers or snowmaking, so treat it as a guide rather than a forecast.` Credit "Météo-France" there.

- [ ] **Step 6: Check it in a browser**

Run: `uv run python -m http.server`, then open `http://localhost:8000/?d=<Les Trois Vallées id>&snow=2400`.
Expected:
- The box is ticked, the title reads "Piste km by north-face equivalent altitude", and km above 2,400 m is lower than with the box unticked.
- Unticking restores today's figures exactly (compare with the deployed site), and the URL gains `aspect=0`. Reloading that URL keeps the box unticked, and an old link without `aspect` opens ticked.
- With the box ticked and "By grade" on, blacks switched off: the left column's km and the stacked bars both drop, and the dashed outline matches the "Total" view's bars.
- Clicking Pluviomètre, the profile's snow line sits `f × aa` above the slider's value, computed from the two JSON files. Opening the Val Thorens sub-area instead gives a larger offset, because of its higher median.
- On the map, Pluviomètre fades over a longer stretch than Fond at the same snow line.
- No console errors.

- [ ] **Step 7: Commit**

```bash
git add index.html
git commit -m "Add the aspect-adjusted snow line, on by default"
```

---

### Task 5: Docs

**Files:**
- Modify: `docs/decisions/020-snow-by-aspect.md`:
  - Status → `Proposed: accepted once deployed`;
  - a **Decision** section with this plan's decisions;
  - a section **A against latitude and altitude** with the correlations: latitude r = +0.12 across all 35 massifs; massif mid-span r = +0.68, +18 m per 100 m; north snow line r = +0.02. Include the two figures' findings, and the resort-median check from "Decisions this plan makes" (74 areas, r = 0.51, the same line, typical error 84 m);
  - move "How the site shows it" and "Worldwide" out of Open;
  - code links to `snow_aspect.py` and `snow_aspect.json`.
- Modify: `docs/decisions/README.md` (020's status).
- Modify: `README.md`:
  - "What's on the page": the checkbox and the histogram title;
  - "How it's measured": the shift, A × f, with A from the median altitude;
  - "The snow line" paragraph;
  - project layout: `snow_aspect.py`, `snow_aspect.json`, `.github/workflows/snow-aspect.yml`;
  - "Running it locally": `uv run python snow_aspect.py` is optional, because the committed JSON is used.

- [ ] **Step 1: Make the edits** in 020's current style: short bold-led bullets.
- [ ] **Step 2: Check that the links resolve.** Run `grep -o "](\([^)]*\))" docs/decisions/020-snow-by-aspect.md README.md` and open each relative path.
- [ ] **Step 3: Commit**

```bash
git add docs/decisions/020-snow-by-aspect.md docs/decisions/README.md README.md
git commit -m "Document the aspect-adjusted snow line and its re-fit"
```

# Tasks

## 1. Structure pipeline

- [x] 1.1 In `busyness/params.py`:
  - add `RUN_S_PER_M` = 1.5, `RUN_FLOOR_MS` = 3.3 and `LIFT_RIDE_FACTOR` = 1.5;
  - set `WAIT_S` = 40;
  - replace `LIFTS_PER_HOUR` with `CAPACITY_PER_SKIER` = 5.4;
  - remove `RUN_SPEED` and `flat_speed`;
  - bump `MODEL_VERSION` to 5.

  Each comment cites decision 018. Verify that `grep` finds no remaining use of the removed names in `busyness/` or `tests/`.
- [x] 1.2 In `busyness/network.py`:
  - a run takes max(`RUN_S_PER_M` × drop, length ÷ `RUN_FLOOR_MS`), with route effort on top as today;
  - a lift takes its ride time × `LIFT_RIDE_FACTOR` + `WAIT_S`;
  - rides down follow the lift.

  Add pytest cases for the busyness-network scenarios "A steep run and a gentle run with the same drop", "A near-flat run", "A red and a blue with the same drop and length" and "A lift with a five-minute ride". Verify that `uv run --group busyness --group dev pytest tests/busyness` passes.
- [x] 1.3 In `busyness/villages.py`, size a domain's skiers as its capacity ÷ `CAPACITY_PER_SKIER`. Add a pytest case for the busyness-sectors-villages scenario "Sizing a domain". Verify that the suite passes and `uv run --group dev ruff check busyness tests` is clean.

## 2. Fixtures and engine tests

- [x] 2.1 Rebuild the four test domains:
  1. run `uv run --group busyness python -m busyness build --name <domain> --places cache --force` for each domain;
  2. copy them into the fixtures with `uv run --group busyness python -m tests.busyness.fixtures --domains`;
  3. regenerate the hand-made networks with `uv run --group busyness python -m tests.busyness.fixtures`.

  Verify that the four structure files report `model_version` 5, and that their lift links include 40 s of loading.
- [x] 2.2 Run `npm test` in `busyness-engine/`. Update the engine tests whose expected numbers depend on link times, deriving each new expectation from the scenario, not from the output.
  - In `observations.test.js`:
    - remove the `todo` from "some people ride Prorel down" if it passes;
    - mark "home down Johan Clarey" as `todo`, with its figures, if it fails;
    - refresh the figures in the other `todo` notes.

  Verify that `npm test` passes, with only `todo`s failing.

## 3. Calibration check

- [x] 3.1 Move the exploratory scripts into `prototypes/observed/`, with a short README on how to rerun them:
  - the tracked-day reader (`observed/` and `tests/observed/`);
  - the queue analysis (`queues.py`);
  - the KPI scripts (`kpis_obs.py`, `kpis_model.mjs`).

  Strip the tests and the ports-and-adapters scaffolding the owner called out as too much. Verify that `python -m prototypes.observed` (or the README's command) rereads `data/slopes_data` and writes `data/observed/`, and that nothing under `data/` is tracked by git.
- [x] 3.2 Rerun the KPIs on the rebuilt fixtures for Grandvalira, Les Trois Vallées and Tignes–Val d'Isère. Verify:
  - descent pace is within 185–206 s per 100 m. If not, adjust `RUN_S_PER_M`, repeat 2.1, and note it in decision 018;
  - on Grandvalira and Les Trois Vallées, the 90th-percentile queue wait is within 2–5 minutes and the share waiting 5 minutes or more under 10%.

  Record the held-out Tignes–Val d'Isère figures as they come.

  Outcome: on measured pace alone, Grandvalira missed (90th percentile 5.1 minutes, 16% waiting 5 minutes or more). With committed laps on top, both fitted domains meet the targets at capacity ÷ 5.4: Grandvalira 2.9 minutes and 3.4%, Les Trois Vallées 3.8 and 4.0% (decision 019).
- [x] 3.3 Render before and after maps with `node busyness-engine/bin/mapdiff.mjs`, and list the named lifts' morning, day and evening loads and waits:
  - Daille and the Funival;
  - Aravet and Casse du Bœuf;
  - Plein Sud and the Funitel 3 Vallées;
  - the Soldeu gondola and Tarter.

  Verify that the page renders, and that the figures are copied into decision 018.

## 4. Docs

- [x] 4.1 Write `docs/decisions/018-measured-pace.md`:
  - **Context:** pace and population were assumed (004, 016).
  - **Data:** the tracked days: sources, dates, domains, and the private-data handling.
  - **Measurements:** the KPI table, observed against the model before and after.
  - **The fitting:** done on two domains, with the third held out.
  - **The owner's verdicts on the longest waits:** a recording gap, waiting for the car, waiting for friends, and stale lifts.
  - **Results.**
  - **Limits:** one rider, typical weeks, and waits as upper bounds.
  - **Open:** typical or peak day.

  Verify that every number matches 3.2 and 3.3.
- [x] 4.2 Update the other docs:
  - **Decisions 004 and 016:** a note that pace and the population ratio are now from 018.
  - **`docs/known-issues.md`:**
    - Item 8: pace and the population ratio are measured, and the open question becomes typical or peak day.
    - Item 22: the new day queues.
    - The status diagram: skier numbers move from 🔴 to 🟠.
  - **`docs/modelling-review.md`:** the tracked-day findings, the queue analysis, the owner's verdicts, and the stale-lift caution, added once the owner has finished editing it.

  Outcome: all done except `docs/modelling-review.md`, deferred until the owner has finished editing it.

  Verify that the links resolve.

## Workflow follow-up

- Archive with `/opsx:archive` after review.
- Next changes:
  - the lapping rule: choose a lap and commit, with valley lifts quiet by day as its test;
  - walks between level lift bottoms up to about 500 m, with the Aravet spillover trial as evidence;
  - the shape of the day.

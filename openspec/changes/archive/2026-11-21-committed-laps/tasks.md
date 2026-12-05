# Tasks

## 1. Committed laps

- [x] 1.1 In `busyness-engine/src/simulate.js`, port committed laps from the prototype (`scratchpad/commit9/busyness-engine/src/simulate.js`):
  - per-ability lap routes over runs and walks;
  - the per-junction cached lifts on offer (at most `LAP_K` within `LAP_MAX_MIN`, nursery lifts excluded), with appeal as busyness-laps;
  - weights refreshed with the lap choices;
  - the arrival ring into queues;
  - departures flushed along routes by window;
  - the fallback to junction pulls.

  Add `LAP_TAU_MIN` (20), `LAP_MAX_MIN` (45) and `LAP_K` (15) to `params.json`, with an `_about` note citing decision 019. Verify that "skiers are conserved every step" passes, counting skiers in the arrival ring.
- [x] 1.2 Make queue waits count as time in `laps.js` and `simulate.js`:
  - pulls divide by e ^ (wait ÷ `LAP_TAU_MIN`);
  - lap appeal multiplies by e ^ (−wait ÷ `LAP_TAU_MIN`);
  - remove `QUEUE_TOLERANCE_MIN`.

  Add engine tests for the busyness-laps and busyness-queues scenarios:
  - "Two equal lifts, one further away" (about 73%);
  - "A queue counts like the time to get there" (half);
  - "A bigger lift further away" (about 45%);
  - "A black on the only way";
  - "No lift within reach on skis";
  - "A lift only reachable by another lift";
  - "Two lifts at different heights, a run away" (2/3);
  - "Two equal lifts, one with a queue" (about 27%).

  Rewrite the existing pull tests that assumed the queue factor. Verify that `npm test` passes.
- [x] 1.3 Add engine tests for the busyness-day-simulation scenarios on hand-made networks:
  - "Skiing past a junction";
  - "Traffic on the way";
  - "Arriving at a queue".

  Verify that `npm test` passes.

## 2. Going home

- [x] 2.1 Port the home-by rule:
  - per-village home times with current waits, refreshed with the home routes from `HOME_FROM_H`;
  - the per-skier hazard at lap choices;
  - `goHome` at `CLOSE_H` in place of `HOME_H`;
  - the simulation to `EVENING_TO_H` 17.5;
  - the evening view to `EVENING_VIEW_TO_H` 17;
  - `homeAt` (16:30, 17:00) in the report.

  Add the constants to `params.json`: `HOME_BY_MEAN_H` 15.75, `HOME_BY_SD_H` 0.5, `HOME_FROM_H` 12, `HOME_MARGIN_MIN` 10, `HOME_LAP_MIN` 20 and `CLOSE_H` 16.5. Add tests for:
  - "Two skiers at different distances from home";
  - "Departures spread over the afternoon";
  - "Still lapping at closing";
  - "Home by a fixed time".

  Update "a ride down over capacity queues at its top", which assumed everyone heads home at once, so that it tests a ride down at closing. Verify that `npm test` passes.
- [x] 2.2 Port the afternoon pull home. Add a test for "Two equal lifts at different distances from home" (about 73% at 13:00, half at 11:00). Verify that `npm test` passes.
- [x] 2.3 Profile the engine on Les Trois Vallées, and bring its Node run time to 15 s or less, from the prototype's 28 s. Record the before and after times and what changed. Verify that `bin/run.mjs`, or a timing script, reports it, and that results are unchanged beyond rounding.
- [x] 2.4 Run the four test domains with `ALT_RATIO` 1 and 2, and record the differences in stay-at-height, sector switching and named lifts for decision 019. Verify that `ALT_RATIO` stays at 2, with the figures recorded.

## 3. Calibration

- [x] 3.1 Rerun the observation tests.
  - Refresh the figures in the `todo` notes.
  - Remove the `todo` from any that now pass.
  - Record any newly failing test with its figures, and say whether the cause has been tested by switching inputs off.

  Verify that `npm test` passes, with only `todo`s failing.
- [x] 3.2 Re-tune `CAPACITY_PER_SKIER` (in `busyness/params.py`) against the tracked queue KPIs, using `prototypes/observed/kpis_obs.py` and `kpis_model.mjs`:
  - fit on Grandvalira and Les Trois Vallées;
  - hold out Tignes–Val d'Isère;
  - targets: 90th-percentile wait 2–5 minutes, and under 10% of boardings waiting 5 minutes or more.

  Rebuild the test domains. Verify that the fitted domains meet the targets, and record the held-out figures.
- [x] 3.3 Tune `LAP_TAU_MIN` (15, 20, 30) against the tracks' stay-at-height figures (next lift within 150 m of the same height about 60%, 300 m or more lower about 9%) and sector switching (17–24%), one value for all domains. Repeat 3.2 if it moves. Verify that the chosen value and every domain's figures are recorded.
- [x] 3.4 Render before and after maps with `node busyness-engine/bin/mapdiff.mjs`, and list the named lifts' morning, day and evening loads and waits:
  - Daille and the Funival;
  - Aravet and Casse du Bœuf;
  - Cucumelle and the Grande Motte;
  - Plein Sud and the Funitel 3 Vallées;
  - the Soldeu gondola and Tarter.

  Verify that the page renders and the figures go into decision 019.

## 4. Docs

- [x] 4.1 Write `docs/decisions/019-committed-laps.md`:
  - **Context:** the drift and the 15:00 turn.
  - **The tracks' evidence:** stay at height, sector switching, last lifts, distance from the end point by hour, and home-by times.
  - **Each rule.**
  - **What the prototypes rejected, and why:**
    - fitted per-lift multipliers;
    - goals to other sectors;
    - lap value as vertical per minute;
    - the queue factor;
    - the village quota.
  - **Results:** the tables from 3.2–3.4.
  - **Limits:** one rider, typical weeks.

  Verify that every number matches 3.2–3.4.
- [x] 4.2 Update the other docs:
  - **Decision 006:** laps now commit; pulls only for sectors and the fallback.
  - **Decision 015:** queues count as time.
  - **Decision 017:** home-by times and closing.
  - **`docs/known-issues.md`:**
    - Item 18 (valley drift): close it or say what remains.
    - Item 22: the day queues.
    - Item 8 "Other guesses": the new constants.
    - The status diagram.
  - **`docs/modelling-review.md`:** only if the owner has finished editing it.

  Verify that the links resolve.

## Workflow follow-up

- Archive `measured-pace` before archiving this change, since both touch busyness-laps.
- Archive with `/opsx:archive` after review.
- Next:
  - `station-links` (proposed): level lift bottoms up to 500 m, and link pace by where the link leads;
  - the morning observations;
  - the school-holiday tracks, when available.

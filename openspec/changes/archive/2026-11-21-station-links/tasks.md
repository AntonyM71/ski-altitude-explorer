# Tasks

## 1. Station links

- [x] 1.1 In `busyness/params.py`, add `LIFT_LEVEL_WALK_M` (500), `LIFT_LEVEL_RISE_M` (10) and `SKATE_RISE_M` (10), and bump `MODEL_VERSION` to 6. In `station_walks`, add the level rule. Add pytest cases for the busyness-network scenarios:
  - "Level lift bottoms further apart";
  - "Lift bottoms too far apart" (300 m, 25 m);
  - "Two lift bottoms a short walk apart".

  Verify that the suite passes.
- [x] 1.2 Time each station link by "Pace on links between lift stations":
  - walked towards a gondola, cable car, funicular or railway, or where it climbs more than `SKATE_RISE_M`;
  - otherwise skated, at length ÷ `RUN_FLOOR_MS` × the near-flat route effort;
  - at least `WALK_S`.

  Add pytest cases for:
  - "Skating to a chairlift" (about 170 s);
  - "Walking to a gondola" (400 s);
  - "Uphill to a chairlift" (184 s);
  - "A very short skate" (30 s).

  Verify that the suite and ruff pass.
- [x] 1.3 List every link the level rule adds in the four test domains: the two lifts, distance, height difference, and skated or walked each way. Ask the project owner to confirm each before going further. Verify that the list is in decision 005's update, and that the owner's verdicts are recorded.

## 2. Results

- [x] 2.1 Rebuild the four test domains and the hand-made networks, then run `npm test`. Update any engine test whose numbers depend on station-link times, deriving the new expectations from the scenario. Verify that both suites pass, with only `todo`s failing.
- [x] 2.2 Render before and after maps with `node busyness-engine/bin/mapdiff.mjs`. Record the day and evening loads and waits at the newly linked lifts, including the Aravet and Casse du Bœuf pair. Verify that the figures are in the docs.

## 3. Docs

- [x] 3.1 Update decision 005 with the level rule, the pace rule, the review list from 1.3 and the results from 2.2. Close known issue 19 if the pair is linked, and note the pace rule in `docs/observations.md` if it isn't there. Verify that the links resolve.

## Workflow follow-up

- Apply after `committed-laps`, so valley queues are measured without the lapping drift.

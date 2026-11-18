# Proposal

## Why

The model's pace was assumed, not measured: runs at a fixed speed by grade, lift rides at their estimated ride time plus 90 s, and a domain's skiers set at its lift capacity ÷ 3.5. The project owner's tracked days (21 days, five domains, about 180 lift rides) now give measured figures. They show runs skied about twice as slowly as modelled, lift rides about 1.5× as long, and much shorter waits at quiet lifts. The fast laps mean too many skiers come back to the lifts, so the model builds queues the tracks don't show: a 90th-percentile day wait of 12–35 minutes, against the tracks' 3–4. Pace should be fixed before the lapping rule and the shape of the day, because both build on it.

## What Changes

- **Run times from vertical drop.** A run takes 1.5 s per metre of drop (`RUN_S_PER_M`), short stops included, and is skied no faster than 3.3 m/s along its line (`RUN_FLOOR_MS`). This replaces the speeds by grade (`RUN_SPEED`). The tracks show the descent rate barely depends on grade once stops are included.
- **Lift rides take 1.5× their ride time** (`LIFT_RIDE_FACTOR`), with a fixed loading time of 40 s (`WAIT_S`, was 90).
- **Fewer skiers:** a domain's skiers are its lift capacity ÷ 5.4 (`CAPACITY_PER_SKIER`, replacing `LIFTS_PER_HOUR` = 3.5). This is 0.65 of today's skiers, tuned against the tracked queues on two domains and checked on a third.
- **A new decision record (018)** gives the measurements, the tuning and the held-out check, and states the limits: one rider, mostly in weeks outside the school holidays.
- **Not in this change:**
  - **the walk between two level lift bottoms 400 m apart.** A trial showed it lets one valley lift's queue spill over to its neighbour.
  - **valley lifts filling by day,** which is the lapping rule.
  - **the shape of the day:** arrivals, lunch and going home.
  - **whether the overlay shows a typical or a peak day.** The population tuned here matches the tracked days, which were mostly typical days.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `busyness-network`: a new requirement, "Link times from measured pace": how long runs and lifts take.
- `busyness-sectors-villages`: "Skiers live in villages in proportion to their own lifts" changes the domain's total from capacity ÷ 3.5 to capacity ÷ 5.4.
- `busyness-laps`: "Flat runs are slow" keeps its behaviour by a new mechanism: the speed floor, plus route effort, in place of speeds by grade scaled by gradient.

## Impact

- **Structure pipeline (`busyness/`):**
  - `params.py`: new constants `RUN_S_PER_M`, `RUN_FLOOR_MS`, `LIFT_RIDE_FACTOR` and `CAPACITY_PER_SKIER`; changed `WAIT_S`; removed `RUN_SPEED` and `flat_speed`; `MODEL_VERSION` bumped.
  - `network.py`: run and lift link times.
  - `villages.py`: the domain's total skiers.
  - Tests.
- **Engine (`busyness-engine/`):** no code change. Times arrive in the structure files. The hand-made test networks and the four test domains' structure files are rebuilt, and tests that depend on times are updated.
- **Results:**
  - Queues fall everywhere. In trials, the share of skiers queuing at noon fell from 28–42% to 4–14%.
  - Morning loads fall too, so some morning observations from decision 011 no longer hold (decision 018 discusses this).
  - One observation test changes: "some people ride a gondola down, never full" passes. (The trial had "home down a black run to the owner's village" failing narrowly; after the rebuild it passes.)
  - One fitted domain still queues more than tracked: 90th-percentile wait 5.1 minutes against 3.0, with 16% of boardings waiting 5 minutes or more against none. Population is left at 0.65 and re-tuned after the lapping rule changes.
- **Docs:**
  - decision 018 (new);
  - notes in decisions 004 and 016;
  - known issues 8 and 22;
  - `docs/modelling-review.md`.
- Every structure file is rebuilt once, since `MODEL_VERSION` changes.

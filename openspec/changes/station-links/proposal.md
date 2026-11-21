# Proposal

## Why

Links between lift stations are wrong in two ways (known issue 19).

- **Some level lift bottoms aren't joined.** Two valley lift bottoms 400 m apart and almost level (6 m) aren't linked, because links between stations stop at 250 m (`LIFT_WALK_M`), but skiers do go from one to the other. Skiers reaching one bottom can only take its small old gondola or a drag, so its queue had nowhere to spill. In a trial at measured pace, a 400 m link cut that lift's day queue from 38 to 11 minutes, with the overflow taking the bigger chair beside it.
- **Every station link is walked at 1 m/s** (`WALK_SPEED`), skis carried. On near-flat snow skiers skate or pole along, at about a light jog (the owner's tracks: about 8 km/h on 3–6% descents). The exceptions:
  - you walk to a gondola, cable car or funicular, because skis come off to board anyway;
  - you walk or side-step uphill.

## What Changes

- **Level lift bottoms link further apart.** A lift's top or bottom also links to another lift's bottom within 500 m (`LIFT_LEVEL_WALK_M`) where the two are within 10 m of height (`LIFT_LEVEL_RISE_M`), and no run or walk already joins them. The 250 m / 30 m rule stays for stations at different heights.
- **The pace on a station link depends on where it leads:**
  - **walked** at 1 m/s where it leads to a gondola, cable car or funicular, or climbs more than 10 m (`SKATE_RISE_M`);
  - **otherwise skated or poled** at a near-flat run's pace: its length ÷ 3.3 m/s (`RUN_FLOOR_MS`), times the 1.4 route effort, about 8.5 km/h;
  - at least 30 s (`WALK_S`) either way.
- **Unchanged:**
  - the fixed 30 s links between run ends and lift stations;
  - the backup walks out of dead ends, where the ground isn't known.
- **Every new link is reviewed before adopting.** The test domains' new level links are listed for the project owner to confirm, as decision 005 requires for any longer limit: "judged on the test domains' other pairs, not on this one example".

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `busyness-network`:
  - "Walking links at lift stations" gains level links up to 500 m.
  - A new requirement, "Pace on links between lift stations".

## Impact

- **Structure pipeline:**
  - `busyness/network.py`: `station_walks`.
  - `busyness/params.py`: `LIFT_LEVEL_WALK_M`, `LIFT_LEVEL_RISE_M`, `SKATE_RISE_M`, and a `MODEL_VERSION` bump.
  - Tests.
- **Fixtures:** the four test domains are rebuilt.
- **Engine:** no code change.
- **Results:**
  - queues at single valley lifts can spill to a neighbour;
  - routes through lift hubs get quicker where links are skated.

  Expected to be small outside the newly linked pairs.
- **Docs:**
  - decision 005;
  - known issue 19, closed if the pair is linked;
  - decision 019 or a short new record, depending on what lands first.
- **Ordering:** independent of `committed-laps`, but best measured after it, since valley queues then come from transit, not lapping drift.

# Design

## Context

`station_walks` in `busyness/network.py` links each lift's top and bottom to every other lift's bottom within `LIFT_WALK_M` (250 m) and `LIFT_WALK_RISE_M` (30 m), unless runs or walks already reach it. Each link takes max(`WALK_S`, distance ÷ `WALK_SPEED`), the same both ways. The structure records each lift's type, so the link can know what it leads to.

## Goals / Non-Goals

**Goals:**
- Join level lift bottoms that skiers move between.
- Time station links as skiers actually travel them.

**Non-Goals:**
- **Changing the 30 s run-to-station links or the dead-end walks.** Those are map-gap backups, over ground of unknown kind.
- **Using OpenStreetMap paths** (footways, `piste:type=connection`) to decide what's walked. That's possible later, if the lift-type rule misjudges.

## Decisions

- **A second, level rule, not a longer limit for everything.** Raising `LIFT_WALK_M` to 500 m for any height would link stations up to 30 m apart over 500 m, which aren't reachable on foot in practice. The level rule (within 10 m of height over up to 500 m) covers flat valley bases and hubs only.
- **Pace by destination, per direction.** Each direction is a separate link already, so each takes its own pace:
  - **Walked:** towards a gondola, cable car, funicular or railway, whose cabins are boarded with skis off, or where the link climbs more than 10 m (`SKATE_RISE_M`).
  - **Skated:** otherwise, at the near-flat run pace already in the model: length ÷ `RUN_FLOOR_MS` × the under-6% route effort (1.4). That's about 8.5 km/h, close to the tracks' 7.9 km/h on 3–6% descents. Reusing these values avoids a new speed constant.
  - **Mixed lifts:** chairs and cabins on one line count as chairs, because many skiers board the chairs with skis on.
- **`MODEL_VERSION` 5 → 6,** since structure files change.

## Risks / Trade-offs

- **[Unwanted links]** → A 500 m level link could cross a river, a road or a village centre, which skiers would walk, not skate, or not take at all. Task 1.3 lists every new link in the test domains for the owner to confirm before adopting, and limits or exceptions follow from that review, not from one example.
- **[Faster hubs shift routes]** → Skated links are 2.4 times as fast as today's walks. Routes through lift hubs may change, which shows in the maps.

## Migration Plan

Rebuild every domain once (`MODEL_VERSION`). Roll back by reverting the change.

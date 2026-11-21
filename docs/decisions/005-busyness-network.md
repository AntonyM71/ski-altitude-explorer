# 005. Build a lift and run network, with wide joins at lift stations

**Status:** Proposed (issue #3, prototype)

**Code:** [busyness/](../../busyness/) (structure: network, villages, sectors) and [busyness-engine/](../../busyness-engine/) (behaviour: laps, commuting, views); see [012](012-busyness-production-architecture.md)

## Context

To trace skiers we need a network of where you can go:
- runs downhill;
- lifts uphill;
- junctions where they meet.

OpenStreetMap draws runs and lifts as separate lines. They rarely share points at lift stations, and a run often just passes near a station.

## Decision

- **Junctions.** Runs are cut wherever another run or a lift ends on them. Line ends within 40 m (`SNAP_M`) join into one junction.
- **Crossings.** Where two runs cross mid-way, both get a junction at the crossing, so skiers can switch from one to the other. Crossings within 40 m of a line's end are left to the end joins. A piece shorter than 1 m (two cuts in one place) is dropped, and its ends become one junction.
- **Direction.** Runs point downhill and lifts uphill, using the altitude at each end.
- **Lifts join only at their ends,** so a run passing under a lift doesn't connect to it.
- **Lift stations are big.** A lift's end joins any run passing within 100 m (`LIFT_STATION_M`).
- **Walking links.** A lift's top links to every run starting within 150 m (`LIFT_TOP_M`). Every run ending within 100 m (`LIFT_BOTTOM_M`) links to its bottom. Each of these walking links takes 30 s.
- **Walks between lift stations** (OpenSpec change `lift-bottom-walks`). A lift's top or bottom also links to another lift's bottom within 250 m (`LIFT_WALK_M`) and 30 m of height (`LIFT_WALK_RISE_M`), but only where runs and walks don't already lead there. These walks took their distance ÷ 1 m/s (`WALK_SPEED`); since `station-links`, their pace depends on where they lead (below).
  - **Why:** at La Daille, the gondola and the Funival start 184 m apart, but nothing joined them, so everyone heading up was sent to the gondola.
  - **Why only gaps:** where a run already joins two lifts, as the run from Roc 1's top to Roc 2's bottom does, a walk beside it would draw skiers off the run.
  - **Never to a lift's top:** you'd walk from Tommeuses' bottom to Mont Blanc's, but not up to the top of Daille.
  - **Pull:** a walk is as attractive as the best run or lift it leads to.
  - **Effect:** across the four test domains, it added 40 walks, mostly at village lift hubs (Soldeu, El Tarter, Pas de la Casa, Les Menuires, Brévières). Val d'Isère's sectors regrouped, because of the walk pull rule rather than the new walks; the project owner accepted the new grouping.
- **Level lift bottoms, and the pace on station links** (OpenSpec change `station-links`, 2026-11-20; `MODEL_VERSION` 6).
  - **Level rule:** a lift's top or bottom also links to another lift's bottom within 500 m (`LIFT_LEVEL_WALK_M`) where the two are within 10 m of height (`LIFT_LEVEL_RISE_M`), and nothing already joins them. The 250 m / 30 m rule stays for stations at different heights.
  - **Pace:** a station link is walked at 1 m/s where it climbs more than 10 m (`SKATE_RISE_M`), or where every lift starting at its end is boarded with skis off (gondola, cable car, funicular, railway: `WALKED_TO`). Otherwise it's skated or poled at a near-flat run's pace, length ÷ 3.3 m/s (`RUN_FLOOR_MS`) × 1.4, about 8.5 km/h. Either way, at least 30 s. Mixed lifts count as chairs.
  - **Why:** Aravet's and Casse du Bœuf's bottoms are 406 m apart and 3 m in height, and skiers go between them, but nothing joined them (known issue 19). On the flat, skiers skate or pole rather than walk, except to cabins they board with skis off ([observations](../observations.md)).
  - **A cabin and a chair at one bottom:** the link is skated, since skiers can skate to the chair. So Casse du Bœuf to Aravet's bottom, where the Mickey drag also starts, is skated in 172 s. Walking whenever any cabin lift starts there is the alternative, if this misjudges.
  - **Owner review:** the rule adds 26 links in the four test domains, all confirmed by the project owner. Times are skated unless marked walked:
    - **Serre Chevalier:** Aravet and Mickey ↔ Casse du Bœuf, 406 m, 172 s each way.
    - **Tignes–Val d'Isère:**
      - Rosset ↔ Tovière, Palafour and Almes, 254 m;
      - Grand Huit ↔ Merles and Replat, 255 m;
      - the Solaise, Olympique and Bellevarde base → the Savonnette T-bars, 262 m;
      - Val Claret's Bollin, Lanches and Perce-Neige base → Tufs, 280 m;
      - the Village and Savonnette tops → Legettaz, 382 m.
    - **Les Trois Vallées:**
      - the Pas du Lac, Plattières and Combes base → an unnamed funicular, 259 m, walked 259 s (110 s back, skated);
      - Petit Moriond's cable car → Ariondaz, Mickey and Belvédère, 420 m, 178 s (back walked, 420 s);
      - Olympe 3's top → Saulire Express, Rhodos, Tougnète and Legends, 355 m;
      - Preyerand's top → Menuires and Roc 1, 269 m, and → Jardin d'Enfants, 461 m;
      - an unnamed top → the Sources and Rocher de l'Ombre platters, 255 m;
      - Plans' top and Doron's top → magic carpets, 397 and 410 m.
    - **Grandvalira:**
      - TK Moreto's top → Les Antenes, 428 m;
      - an unnamed top → Pic Blanc, Cubil and Coma Blanca, 341 m;
      - five links of 266–467 m to nursery tows (Solana, Escola, Riberal twice, Bassots).
  - **Effect** (day load ÷ capacity and wait, before → after, with committed laps):
    - Aravet 0.14× → 0.28× and Casse du Bœuf 0.24× → 0.34×, both with no queue. Why both rise hasn't been tested.
    - Daille 0.48× → 0.35×, and the Funival 0.33× → 0.29×.
    - Longest day waits are slightly shorter: Tignes–Val d'Isère 6.5 → 4.9 minutes, Les Trois Vallées 6.0 → 5.6, Grandvalira 4.8 → 4.1.
    - The track figures move by 1 point at most (019).
    - Les Trois Vallées runs in 15.3 s, against 14.5 s.
    - Maps: `node busyness-engine/bin/mapdiff.mjs --base-domains <earlier structure files>`.
- **Riding down.** Gondolas, cable cars, funiculars and mixed lifts also get a downhill link, ride time plus queue, that can only be used on the way home in the evening (009, 010). Lapping skiers and morning trips never use it, and it carries at most the lift's capacity. Observed: at the end of the day a share of people ride Prorel, Solaise or the Olympique down rather than ski hard, low or icy runs home.
- **Nursery areas are links only.** Nursery lifts are magic carpets and rope tows, plus drag lifts shorter than 300 m. Nursery slopes are green runs under 400 m long that end within 100 m of a nursery lift's bottom, unless they start at another lift's station: those are ways on between lifts (added 2026-11-03, see below). They stay in the network so commuters and people going home can pass through them. But they're left to ski school: lapping skiers ignore them (006), and they don't count as village lifts or morning departures (008).

## Evidence

**Too tight a join funnelled traffic.** At Grandvalira, the Pic Blanc chairlift's top is 20 m from Pista Llarga, 100 m from Jordi Angles and 140 m from Directa I. With only the 40 m join, every Pic Blanc skier was sent down Pista Llarga. It became the domain's busiest run, at about 2,200 skiers an hour, which the project owner questioned. With wider joins, Pic Blanc's riders spread over all three runs, and Pista Llarga drops to about 1,100 an hour.

**Crossings were invisible.** Runs joined only where one ended on another, so a run crossing another in an X didn't connect. At Serre Chevalier, 3 Croix, Lièvre Blanc and Chêne cross the Pylônes black, and the project owner bails out onto them, but the model saw 1,184 m of black with only Draye, a red, at its top. Joining crossings (61 in Serre Chevalier, 22 in Tignes–Val d'Isère, 30 in Grandvalira) breaks Pylônes into stretches of 272, 712, 155 and 113 m. The altitudes of the two runs agree at every crossing found, because OpenSkiMap's heights come from one terrain model.

**Dropped pieces broke runs apart.** Pieces under 1 m long were dropped without joining their ends. That was harmless until crossings were added: a crossing exactly on a shared point, or three runs crossing at one place, put two cuts in the same spot, and Briance fell apart into dead ends, carrying 13 skiers an hour in the evening instead of about 1,000. Each crossing is now counted once, and the ends of a dropped piece are joined.

**Narrow joins also hid the way on.** Mid-mountain stations had no way on downhill, so they looked like dead ends, and dead ends looked like villages (see 008).

**Nursery areas distorted the model, but some are links.** Val Thorens's five magic carpets took about a fifth of its morning departures, and at the top of the Solaise gondola a dozen beginner-area loops each drew as many lapping skiers as Le Plan, the main descent. Removing nursery areas entirely fixed both and stopped the flat Traversée du Laisinant drawing traffic. But it also cut the Solaise back side off from Le Plan and Piste M: the Pim and Pam magic carpets are the only way back up to the gondola's top. Keeping nursery areas as links, with no pull for laps, kept the fixes and restored the route.

## Consequences

- **Spurious walks:** a wide join can connect a station to a run that's actually separated by a fence or cliff. This hasn't been seen yet.
- **Bridges and tunnels:** a run passing over or under another is joined to it as if it crossed. None has been seen in the test domains, but OpenStreetMap's bridge and tunnel tags could exclude them.
- **Missing runs:** a crossing that isn't mapped can't be joined. The project owner bails out of Pylônes onto Mézies, which isn't in the data.
- **Loops:** walking links can climb slightly, so the flow calculation sweeps repeatedly rather than once (see 006).
- **The nursery rules are crude.** A long green beginner run, or a short drag lift that's a real link, can be misclassified.
- **Ways through were marked as nursery slopes until 2026-11-03.** Short greens that started at a real lift's station and ended by a nursery lift were closed to lapping skiers, though they're the way on between two lifts: 20 runs in the test domains. At Les Antenes (Grandvalira), four greens on to Pic Blanc's bottom were closed, so it drew 4,179 lapping skiers an hour for its 2,400 and queued 28 minutes by day. Now a nursery green whose top joins a real lift's station in the network is reopened. The test is on the network, not on distance, because those greens start 113–162 m from Les Antenes' mapped end yet join its station through other runs. Pieces that loop within a station's join don't count as starting there, so beginner slopes beside a big lift's base stay nursery.
- **No buses.** Free valley ski buses aren't in the network, so skiers who end up in the wrong village must ski home, for example along the Traversée du Laisinant to Val d'Isère (see known issues).

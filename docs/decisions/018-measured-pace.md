# 018. Measured pace: run and lift times, and the population, from tracked ski days

**Status:** Proposed (OpenSpec change `measured-pace`): accepted once the overlay is deployed

**Code:**
- [busyness/params.py](../../busyness/params.py): `RUN_S_PER_M`, `RUN_FLOOR_MS`, `LIFT_RIDE_FACTOR`, `WAIT_S` and `CAPACITY_PER_SKIER`.
- [busyness/network.py](../../busyness/network.py) (`build`): run and lift link times.
- [busyness/villages.py](../../busyness/villages.py) (`find_villages`): the domain's skiers.
- [prototypes/observed/](../../prototypes/observed/): the scripts that measured the tracks, and how to rerun them.

## Context

The model's pace and population were assumed, not measured:
- **Runs** were skied at a fixed speed by grade, slowed on gentle gradients (`RUN_SPEED`, `flat_speed`).
- **Lifts** took their ride time plus 90 s for queueing and loading (`WAIT_S`).
- **A domain's skiers** were its lift capacity ÷ 3.5 rides an hour (`LIFTS_PER_HOUR`, [004](004-busyness-from-lift-capacity.md)), which the simulated day showed to be too many ([016](016-resort-populations.md), [017](017-day-simulation.md)): 28–42% of skiers were queuing at noon.

Pace sets how often a skier comes back to a lift, so it sets the queues. It has to be right before the population, the lapping rule and the shape of the day are tuned on top of it.

## Data

The project owner's own tracked days:

| Domain | Month | Days | Lift boardings found |
|---|---|---|---|
| Grandvalira | January 2022 | 5 | 33 |
| Les Trois Vallées | January 2023 | 3 | 35 |
| Paradiski | January 2025 | 6 | 39 |
| Via Lattea | March 2025 | 4 | 36 |
| Tignes–Val d'Isère | January 2026 | 3 | 36 |
| **All** | | **21** | **179** |

- **Sources:** the Slopes app's exports, Apple Health's export (the watch's own workouts, and Slopes' copies of its days), and the Paradiski resort app (session totals only, no track). Where a day was recorded more than once, the source with the most track points is used.
- **Matching:** each lift ride is a stretch of the track along a mapped lift line (OpenSkiMap, `data/runs/`) that climbs at least 30 m. The wait is the time spent within 100 m of the lift's bottom before boarding. Each wait is classed as a queue, waiting for a cable car or funicular, a recording gap, a break, ambiguous, or off the map; 153 of the 179 are queues.
- **Private data:** the tracks and health exports stay in `data/slopes_data/`, and everything the scripts write stays in `data/observed/`. `data/` is git-ignored. Only aggregates, like those below, go into the docs.

## Measurements

Observed against the model before and after this change, on the three test domains with tracks. The model's figures are boarding-weighted over the day window (11:00–14:30). A wait includes loading in both.

| | Grandvalira | Les Trois Vallées | Tignes–Val d'Isère |
|---|---|---|---|
| Descent, s per 100 m vertical: tracks | 196 | 194 | 185 |
| ...model before → after | 112 → 201 | 127 → 200 | 108 → 189 |
| Ride time, tracks ÷ model link, before → after | 1.54 → 1.03 | 1.54 → 1.03 | 1.50 → 1.00 |
| Descent time, tracks ÷ model quickest route, before → after | 2.60 → 1.16 | 2.27 → 1.22 | 2.27 → 1.13 |
| Median wait, min: tracks | 0.5 | 1.4 | 0.7 |
| ...model before → after | 6.9 → 0.7 | 3.1 → 0.7 | 2.7 → 0.7 |
| 90th-percentile wait, min: tracks | 3.0 | 4.1 | 3.0 |
| ...model before → after | 34.9 → 5.1 | 20.5 → 3.5 | 12.5 → 6.8 |
| Boardings waiting 5 min or more: tracks | 0% | 6.9% | 3.3% |
| ...model before → after | 55% → 16% | 33% → 4.9% | 38% → 14% |
| Skiers queuing at noon, model before → after | 42% → 4% | 28% → 4% | 42% → 14% |

- **Descents were about twice as slow as modelled,** and the tracks' descent rate barely depends on grade once stops are included. So a run's time now comes from its drop: 1.5 s per metre (`RUN_S_PER_M`), short stops included, but no faster than 3.3 m/s along its line (`RUN_FLOOR_MS`), so a near-flat run doesn't take almost no time. Route effort (1.4× on gentle runs, 1.3× on very steep ones) stays on top, so flat runs still feel slow in route choice.
- **Rides took about 1.5× their recorded or estimated ride time** in every domain, probably including slowing at stations and getting off. A lift link is now its ride time × 1.5 (`LIFT_RIDE_FACTOR`) plus 40 s of loading (`WAIT_S`, was 90). The tracks' median from reaching a lift's bottom to riding is 0.5–1.4 minutes, loading included.
- **After the rebuild,** the model's ride times match the tracks (1.00–1.03) and its descent pace is within the tracks' 185–206 s per 100 m on all three domains, so `RUN_S_PER_M` was not adjusted. Its quickest routes are still 13–22% faster than the descents skied, which aren't always the quickest way.

## The fitting

Pace was fixed first, then the population was scaled to match the tracked queues on two domains, with the third held out. These are the trial's figures (a scratch copy of the engine with the new times, without route effort on runs), scaling every village's skiers by the same factor of today's capacity ÷ 3.5:

| Share of capacity ÷ 3.5 | Grandvalira: 90th pct / 5 min+ | Les Trois Vallées: 90th pct / 5 min+ | Tignes–Val d'Isère (held out): 90th pct / 5 min+ |
|---|---|---|---|
| 0.5 | 1.6 min / 0% | 0.7 min / 4.0% | 3.7 min / 7.9% |
| 0.6 | 3.7 min / 0% | 1.9 min / 4.0% | 5.5 min / 10.7% |
| 0.65 | 5.0 min / 16% | 3.4 min / 4.9% | 6.6 min / 13.5% |
| 0.7 | 6.5 min / 29% | 4.3 min / 4.6% | 6.0 min / 13.0% |
| 0.8 | 9.7 min / 26% | 7.5 min / 13.9% | 6.9 min / 11.9% |
| 1 | 16.5 min / 41% | 13.4 min / 16.0% | 8.3 min / 20.6% |
| **Tracks** | **3.0 min / 0%** | **4.1 min / 6.9%** | **3.0 min / 3.3%** |

- **Grandvalira fits best at about 0.6, Les Trois Vallées at about 0.7.** One global value is kept: 0.65, which is capacity ÷ 5.4 (`CAPACITY_PER_SKIER`). Per-domain values would fit the tracks by construction and wouldn't generalise.
- **Grandvalira's share waiting 5 minutes or more jumps from 0% to 16% between 0.6 and 0.65.** Four lifts cross the line together: the Tarter gondola (a 5.9-minute queue), the Tarter, Riba and Pi de Migdia chairs (4.5–4.6 minutes, 5 minutes with loading). Together they carry 16% of the day's boardings. So at 0.65 Grandvalira sits just outside the target of a 2–5-minute 90th percentile and under 10% waiting 5 minutes (5.1 minutes and 16% after the rebuild). The figure is coarse at this size, and the population wasn't tuned further to move it.
- **The held-out domain is busier than tracked:** a 6.8-minute 90th percentile and 14% waiting 5 minutes or more, against 3.0 minutes and 3.3%. Its long queues are at valley lifts: Daille (70 minutes by day), the Funival (37) and Rosset (6). Whether the lapping rule explains them is untested here; it's the next change.

## The owner's verdicts on the longest waits

The project owner checked the longest tracked waits against memory. The explanations were of four kinds:
- **A recording gap:** the app stops logging when still, so a gap inside a wait can't be read. The longest wait found outside breaks, 23 minutes, is one.
- **Waiting for the car:** a cable car or funicular runs on a timetable, so waiting up to a cycle is normal, not a queue.
- **Waiting for friends:** long still spells at a lift's bottom, not a queue's creep.
- **Stale lifts:** the map is current, but the tracks are from 2022–2026. A track on a lift replaced since (the old Roche de Mio gondola at Paradiski) matches whichever current lift runs nearest, so its wait lands on the wrong lift.

So the tracked waits are upper bounds on the queues, and only the waits classed as queues are used.

## Results

Same engine, structure files before and after (`node busyness-engine/bin/mapdiff.mjs`, adapted to run the old structure files as "before"):

| Domain | Skiers, before → after | Queuing at noon | Longest day queues, minutes |
|---|---|---|---|
| Grandvalira | 25,154 → 16,304 | 42% → 4% | Tarter gondola 51 → 6, Tarter chair 45 → 5, Riba 33 → 4 |
| Les Trois Vallées | 73,739 → 47,794 | 28% → 4% | Gros Murger, La Tania 62, Bettex 60 → Altiport, Inuits 19, Morel 6 |
| Serre Chevalier | 18,928 → 12,268 | 28% → 8% | Aravet 171 → 39, Mickey 171 → 39 |
| Tignes–Val d'Isère | 37,266 → 24,154 | 42% → 14% | Daille 209 → 70, Funival 125 → 37, Rosset 34 → 6 |

The lifts named in observations, load against capacity and wait in minutes:

| Lift | Morning, before → after | Day, before → after | Evening, before → after |
|---|---|---|---|
| Daille | 0.95× 18 → 0.80× 2 | 1.00× 209 → 1.00× 70 | 1.02× 79 → 0.50× 5 |
| Funival, 1,593 m piece | 0.98× 13 → 0.78× 0 | 1.00× 23 → 1.00× 0 | 1.05× 20 → 0.90× 0 |
| Funival, 497 m piece | 0.86× 9 → 0.54× 0 | 1.00× 125 → 1.00× 37 | 1.01× 436 → 1.17× 161 |
| Aravet | 0.99× 18 → 0.93× 3 | 1.00× 171 → 1.00× 39 | 1.03× 211 → 0.83× 24 |
| Casse du Bœuf | 0.90× 2 → 0.48× 0 | 1.00× 17 → 0.94× 0 | 0.67× 5 → 0.39× 0 |
| Plein Sud | 0.93× 2 → 0.51× 0 | 0.79× 0 → 0.38× 0 | 0.27× 0 → 0.12× 0 |
| Funitel 3 Vallées | 0.89× 5 → 0.80× 1 | 0.44× 0 → 0.20× 0 | 0.74× 8 → 0.53× 1 |
| Soldeu gondola | 0.94× 5 → 0.56× 0 | 0.50× 0 → 0.24× 0 | 0.14× 0 → 0.11× 0 |
| Tarter gondola | 1.00× 14 → 0.89× 1 | 1.00× 51 → 1.00× 6 | 0.71× 17 → 0.31× 0 |

**Observations (decision 011):**
- **Now passing:** some people ride Prorel down, never full (Prorel 1 carries 146 an hour down, 6% of its capacity; Prorel 2 204, 8.5%).
- **Still passing:** home down Johan Clarey in the evening, 24th of 151 (11th before). The trial, without route effort on runs, had it 42nd; what makes the difference is untested. The Soldeu gondola is busy in the morning but not swamped, now narrowly (0.56×, against more than 0.5×).
- **Still open, further off:** with fewer skiers, village lifts load less in the morning. The Funitel 3 Vallées is 0.80× (0.89× before; the test wants full), Cucumelle 0.38× and 16th (0.67×, 18th), Pelvoux 22nd of 88 by day (12th), Combe 48th and Lac 89th of 151 (29th and 69th), Lac de la Chambre 80th and 95th of 317 (71st and 79th). They stay marked as known failures with these figures.

## Limits

- **One rider.** The pace is one strong rider's, a carving snowboarder's. If the average skier is slower, laps are longer and the same population queues less, so the population would be set too low.
- **Typical weeks.** The tracked days are mostly outside the school holidays, so the population matches a typical day, not a peak one.
- **Waits are upper bounds:** see the owner's verdicts above.
- **Few boardings:** 33–36 per domain, so a 90th percentile rests on the longest three or four waits.
- **The Funival is mapped as two lifts** (1,593 m and 497 m). The short piece holds its queues.

## Open

- **Typical day or peak day for the overlay?** It changes only `CAPACITY_PER_SKIER`, not the approach. To be settled with the project owner before the lapping change re-tunes the population.

## Alternatives considered

- **Scaling today's speeds by grade by one factor.** It keeps the grade dependence the tracks don't show: measured reds and blacks needed 3–4.6× slower speeds, greens and blues 1.3–1.65×.
- **Per-domain or per-lift tuning.** It would fit the tracks by construction and not generalise.
- **A walk between level lift bottoms up to 400 m apart.** Trialled: it let one valley lift's queue spill over to its neighbour (Aravet). Left for its own change.

## Consequences

- **Every structure file is rebuilt once** (`MODEL_VERSION` 5).
- **Commuting shifts:** slower times lengthen every route, so the gravity model (`DECAY_MIN` = 60) sends commuters to nearer sectors. Not re-tuned here.
- **Rerunning the measurements:** [prototypes/observed/README.md](../../prototypes/observed/README.md).

# 019. Committed laps, and going home in time

**Status:** Proposed (OpenSpec change `committed-laps`): accepted once the overlay is deployed

**Code:**
- [busyness-engine/src/simulate.js](../../busyness-engine/src/simulate.js): committed laps, home-by times, closing, and the evening.
- [busyness-engine/src/laps.js](../../busyness-engine/src/laps.js): `lapAppeal`, and junction pulls with queues counted as time.
- [busyness-engine/src/params.json](../../busyness-engine/src/params.json): `LAP_TAU_MIN`, `LAP_MAX_MIN`, `LAP_K`, `HOME_BY_MEAN_H`, `HOME_BY_SD_H`, `HOME_FROM_H`, `HOME_MARGIN_MIN`, `HOME_LAP_MIN`, `CLOSE_H`, `EVENING_TO_H` and `EVENING_VIEW_TO_H`.
- [prototypes/laps_check.mjs](../../prototypes/laps_check.mjs): the figures below, for any setting.

## Context

After measured pace ([018](018-measured-pace.md)) two problems were left.

- **Lapping skiers drifted down to valley lifts.** They chose at every junction by pull ([006](006-laps-flow.md)), with no idea where they were heading, and every junction offers a way down. At a valley lift with no way round they could only queue. Daille still ran full by day with a 70-minute queue, the Funival's lower piece 37 minutes and Aravet 39. The owner remembers those lifts as relatively quiet by day.
- **Everyone turned for home at 15:00 (`HOME_H`) from wherever they were.** Skiers far from home got home late: 11–27% weren't home when the simulated day ended at 16:30.

## The tracks' evidence

From the owner's tracked days (018 describes the data):

- **Laps stay at height.** Of next lifts from a lift's top, about 60% start within 150 m of the same height, and about 9% start 300 m or more lower. 6–14% are the same lift again, and 17–24% are in another sector.
- **The day ends gradually.** Last lifts run from about 14:00 to 16:15, with a median of 15:19, and the median arrival at the day's end point is about 15:35. Home-by times are taken as normal across skiers, with a mean of 15:45 and a standard deviation of 30 minutes.
- **The afternoon is spent nearer home.** On full days, the median distance from the day's end point is about 3 km until 14:00, 2.2 km at 14:00, and 1.2 km at 15:00.

## Decision

- **A lapping skier commits to their next lift** (busyness-laps, busyness-day-simulation).
  - **Choosing:** at a junction, lapping skiers divide over the lifts they can reach on skis (runs and walks only), in proportion to each lift's appeal: capacity ÷ 800 (`LIFT_PULL`) × its altitude factor × e ^ (−(the time to get there as the group feels it + its current wait) ÷ 20 minutes (`LAP_TAU_MIN`)).
  - **Which lifts:** each ability group considers at most the 15 (`LAP_K`) most appealing before queues, within 45 minutes (`LAP_MAX_MIN`). Nursery lifts are never considered. Where no lift can be reached on skis, skiers divide by junction pulls as before.
  - **Getting there:** each share goes straight into an arrival ring for its lift and village, and joins the queue when it arrives. Its run traffic is tallied per view window and spread along the route at each choice refresh (every 5 minutes), at 15:00, and at the end. A run's traffic counts in the window the skier set off in, which over windows of 1.5–3.5 hours is immaterial.
- **A queue minute counts as a travel minute,** in lap choices and in junction pulls, which divide a lift's pull by e ^ (wait ÷ `LAP_TAU_MIN`). `QUEUE_TOLERANCE_MIN` and its 1 + wait ÷ 10 minutes factor are removed.
- **Skiers head home in time.** From 12:00 (`HOME_FROM_H`), at each lap choice, the share heading home is (F(x) − F(x − 20 min)) ÷ (1 − F(x − 20 min)):
  - F is the home-by distribution, N(15:45, 30 min) (`HOME_BY_MEAN_H`, `HOME_BY_SD_H`);
  - x is now + the time home from the junction + 10 minutes (`HOME_MARGIN_MIN`);
  - 20 minutes (`HOME_LAP_MIN`) stands for the skier's previous choice.

  This counts the skiers whose home-by time came within reach since their last choice, without carrying each skier's time. The time home is per village, at the evening pace (intermediate feel) with current waits, refreshed with the home routes every 15 minutes from 12:00.
- **An afternoon pull home.** From 12:00, a lift's appeal is also multiplied by e ^ (−the time home from its bottom ÷ `LAP_TAU_MIN`).
- **Lifts close at 16:30 (`CLOSE_H`).** Everyone still out then heads home from where they are, as everyone did at 15:00 before. The day runs to 17:30 (`EVENING_TO_H`), the evening view covers 15:00–17:00 (`EVENING_VIEW_TO_H`), and the report gives the share home every half hour from 12:00.
- **Kept:**
  - **`ALT_RATIO` 2:** switching it off barely changes the track figures (below), but it keeps valley lifts quieter, and it's the hook for weather scenarios.
  - **`CAPACITY_PER_SKIER` 5.4:** the re-tune below.

### What the prototypes rejected

| Tried | Why rejected |
|---|---|
| Junction pulls with a fitted multiplier per lift | Fits the tracks by construction, and wouldn't hold for other domains or busier days. |
| Goals in other sectors | Overshot sector switching, and funnelled skiers through small lifts and drags on the way. |
| Lap value as vertical per minute | Overloaded the big-vertical lifts. |
| Committed laps with the old queue factor, 1 + wait ÷ 10 minutes | A 25-minute queue for a drag cost less than 15 minutes of skiing to another lift: top drags queued 25 minutes and the Grande Motte 29. |
| `LAP_TAU_MIN` 10 | Longest day queues 16–29 minutes, against 7 at 20, with similar track figures. |
| A village-wide departure quota | Sent far-away skiers home late: 16–19% of one village's skiers were home at 15:45, against 50% wanting to be. |
| Home times without current waits | Skiers misjudged a 41-minute evening queue and got home late. |
| Without the afternoon pull home | One domain kept a 21–24-minute evening queue of skiers coming back from its far side. Switching the pull on removed it. |

## Results

On the four test domains. "Before" is the engine at commit 621be36 (measured pace).

**Named lifts** (load ÷ capacity / wait beyond loading, minutes; maps: `node busyness-engine/bin/mapdiff.mjs`):

| Lift | Morning, before → after | Day, before → after | Evening, before → after |
|---|---|---|---|
| Daille | 0.80× 2 → 0.43× 0 | 1.00× 70 → 0.48× 0 | 0.50× 5 → 0.19× 0 |
| Funival | 0.78× 0 → 0.63× 0 | 1.00× 0 → 0.33× 0 | 0.90× 0 → 0.18× 0 |
| Grande Motte | 0.27× 0 → 0.40× 0 | 0.77× 0 → 0.73× 1 | 0.07× 0 → 0.04× 0 |
| Aravet | 0.93× 3 → 0.68× 0 | 1.00× 39 → 0.14× 0 | 0.83× 24 → 0.12× 0 |
| Casse du Bœuf | 0.48× 0 → 0.41× 0 | 0.94× 0 → 0.24× 0 | 0.39× 0 → 0.07× 0 |
| Cucumelle | 0.38× 0 → 0.43× 0 | 0.36× 0 → 0.77× 0 | 0.17× 0 → 0.16× 0 |
| Plein Sud | 0.51× 0 → 0.46× 0 | 0.38× 0 → 0.67× 0 | 0.12× 0 → 0.17× 0 |
| Funitel 3 Vallées | 0.80× 1.5 → 0.80× 1.5 | 0.20× 0 → 0.52× 0 | 0.53× 1 → 0.42× 0 |
| Soldeu gondola | 0.56× 0 → 0.64× 0 | 0.24× 0 → 0.50× 0 | 0.11× 0 → 0.26× 0 |
| Tarter gondola | 0.89× 1 → 0.72× 0 | 1.00× 6 → 0.45× 0 | 0.31× 0.5 → 0.29× 0 |

The Funival's 497 m piece is no longer among the longest queues. Valley lifts are quiet by day, and high lifts (Cucumelle, Plein Sud) gain.

**The day:**

| | Grandvalira | Les Trois Vallées | Serre Chevalier | Tignes–Val d'Isère |
|---|---|---|---|---|
| Not home at 16:30, before → after | 24% → 4% | 27% → 9% | 11% → 10% | 24% → 6% |
| Not home at 17:00, after | 0% | 1% | 1% | 1% |
| Queuing at noon, before → after | 4% → 5% | 4% → 2% | 8% → 0% | 14% → 7% |
| Longest day waits before, minutes | Tarter gondola 6 | Altiport and Inuits 19 | Aravet and Mickey 39 | Daille 70, Funival 37 |
| Longest day waits after, minutes | Colibrí 4.8, Cortals III 4.1 | Pointe de la Masse 6.0, Doron 5.7 | Orée du Bois 1.1 | Bollin 6.5, Lanches 6.0, Perce-Neige 5.9 |

Before, "not home at 16:30" is the share not home at the old day's end.

**Next lift from a lift's top** (within 150 m of the same height / 300 m or more lower / the same lift / another sector; tracks about 60 / 9 / 6–14 / 17–24%), and the longest day wait, by `LAP_TAU_MIN`:

| `LAP_TAU_MIN` | Grandvalira | Les Trois Vallées | Serre Chevalier | Tignes–Val d'Isère |
|---|---|---|---|---|
| 15 | 70 / 6 / 13 / 11%; 4.8 min | 58 / 10 / 11 / 14%; 3.2 | 46 / 15 / 15 / 31%; 1.4 | 67 / 12 / 15 / 19%; 5.0 |
| **20** | 69 / 6 / 13 / 11%; 4.8 | 57 / 10 / 11 / 14%; 6.0 | 45 / 16 / 14 / 31%; 1.1 | 67 / 12 / 15 / 19%; 6.5 |
| 30 | 68 / 7 / 13 / 11%; 5.0 | 56 / 10 / 10 / 14%; 13.1 | 45 / 18 / 14 / 30%; 0.9 | 67 / 12 / 15 / 19%; 8.9 |

The track figures move by 1–3 points across 15–30 minutes, which is less than one rider's tracks can resolve. Only the queues separate the values. `LAP_TAU_MIN` stays at 20, one value for every domain.

**`ALT_RATIO` 1 against 2:** the next-lift figures move by at most 3 points. By day, without the altitude factor, valley lifts get busier and high ones quieter:
- Daille 0.48× → 0.60×, the Funival 0.33× → 0.40×, Aravet 0.14× → 0.21×;
- the Tarter gondola 0.45× → 0.68×, the Soldeu gondola 0.50× → 0.59×;
- the Grande Motte 0.73× → 0.53×, Cucumelle 0.77× → 0.59×.

**The population** (skiers × the factor below, of capacity ÷ 5.4; 90th-percentile wait / boardings waiting 5 minutes or more, loading included; fitted on Grandvalira and Les Trois Vallées, Tignes–Val d'Isère held out):

| Factor | Grandvalira | Les Trois Vallées | Tignes–Val d'Isère (held out) |
|---|---|---|---|
| 0.9 | 2.0 min / 0% | 2.2 / 2.3% | 4.8 / 4.7% |
| **1.0** | **2.9 / 3.4%** | **3.8 / 4.0%** | **5.3 / 14.7%** |
| 1.1 | 3.7 / 4.4% | 4.8 / 9.5% | 6.9 / 20.5% |
| 1.2 | 5.1 / 10.6% | 6.5 / 11.6% | 8.4 / 39.9% |
| Tracks | 3.0 / 0% | 4.1 / 6.9% | 3.0 / 3.3% |

1.0 fits best, so `CAPACITY_PER_SKIER` stays at 5.4. The design expected queues to fall below the tracks once the drift was gone, but that didn't happen. The held-out domain is still busier than tracked, but less so than under 018 (6.8 minutes, 14%). Its longest queues are now at high chairs, not valley lifts.

**Observations ([011](011-validate-with-observations.md)):** everything that passed still passes. The six open ones stay open, with new figures:
- the Funitel 3 Vallées is unchanged at 0.80× in the morning;
- Lac de la Chambre is 101st and 90th of 317;
- of Henri, Combe and Lac, Henri is now 1st and Lac 20th, but Combe falls to 92nd of 151;
- Edelweiss is 13th by day, with 4% commuters;
- Traverse is 16th and Pelvoux 12th of 88;
- Cucumelle is 0.43× and 17th in the morning.

**Run time,** for Les Trois Vallées in Node: 11.9 s before, 25.7 s for the first port (the prototype's 28 s). Exact speed-ups brought it to 14.0–14.7 s, and every link and wait matches the unoptimised port on all four domains:
- **Route trees:** accumulated per link in typed arrays, not a `Map` per junction (21.8 s).
- **Departures:** tallied in typed arrays on each junction's cached choices, with the pull-home weights cached until waits or home times refresh (18.6 s).
- **Quickest routes:** flat typed adjacency and a reused heap (14.7 s).

Refreshing home routes hourly before 15:00 would also have saved time. It was rejected because it changed some links by up to 13% and one wait by 3 minutes.

## Limits

- **One rider, typical weeks.** The evidence is one strong rider's tracks, mostly outside the school holidays (018).
- **Serre Chevalier stays at height less than the tracks:** 45% within 150 m, against about 60%, and 30–31% to another sector, against 17–24%, at any `LAP_TAU_MIN`. It isn't tuned per domain, so this is open.
- **Morning, lunch and side-tracking aren't modelled.** Morning observations stay open.
- **One home-by distribution for every village.** Distance from home acts only through the time home.

## Consequences

- **Every domain's results are recomputed once,** because `params.json` changes the fingerprint.
- **The evening view's levels fall,** because the same skiers now spread over two hours.
- **Next:**
  - `station-links`: level lift bottoms up to 500 m apart, and link pace by where the link leads;
  - the morning observations;
  - the school-holiday tracks, when available.

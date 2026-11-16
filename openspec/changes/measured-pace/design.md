# Design

## Context

- **Where link times are set:** in the structure pipeline. `busyness/network.py` sets each link's time:
  - a run: its length ÷ (`RUN_SPEED[grade]` × `flat_speed(gradient)`), times `route_effort(gradient)`;
  - a lift: its ride time plus `WAIT_S` (90 s).
- **How the engine uses them:** it reads them from the structure file (`rt`) as both travel time and route time, and has no constants of its own for them.
- **The population:** `busyness/villages.py` sizes a domain's skiers as its lift capacity ÷ `LIFTS_PER_HOUR` (3.5).
- **The values were trialled first:** on a scratch copy of the engine that rewrote each structure's times as it loaded. That copy didn't apply route effort to runs. It was checked against the tracked-day KPIs for three test domains. See proposal.md for why.

## Goals / Non-Goals

**Goals:**
- Set pace and population from measurement. Each value is global (the same in every domain) and traceable to a KPI in decision 018.
- Leave a way to recheck those KPIs after the rebuild.

**Non-Goals:**
- Per-domain or per-lift tuning. It would fit the tracks by construction and wouldn't generalise.
- Different pace by ability. Ability still shapes route choice through its feel factors, which are unchanged.
- Re-tuning other behaviour constants against the new times: `DECAY_MIN`, `QUEUE_TOLERANCE_MIN` and the evening factors.

## Decisions

- **Run time from drop, with a speed floor.** Time = max(`RUN_S_PER_M` × drop, length ÷ `RUN_FLOOR_MS`).
  - **The drop term:** with stops included, the tracks' descent rate is 24–28 m a minute on every grade, so drop predicts time better than grade does.
  - **The floor:** stops a near-flat run from taking almost no time; 3.3 m/s is the tracks' typical speed along the run, stops included.
  - **Alternative considered:** scaling today's speeds by grade by a single factor. That keeps the grade dependence the tracks don't show, and measured reds and blacks need 3–4.6×, against 1.3–1.65× for greens and blues.
- **Keep route effort on top.** The trial left it out. Keeping it preserves the existing "flat runs feel slow" behaviour in route choice (known issue 1, the traverse). The cost: flat and very steep runs travel up to 1.4× slower than in the trial. The descent-pace KPI is rechecked after the rebuild. If it falls outside the tracks' 185–206 s per 100 m, `RUN_S_PER_M` is adjusted within this change and the record says so.
- **One ride factor for every lift.** ×1.5 applies to recorded and estimated ride times alike, because the tracks measured it on a mix (1.50–1.54 in each of three domains). It probably includes slowing at stations and getting off. The cable-car capacity formula and its `CABLE_LOAD_S` are untouched: that sets capacity, not ride time.
- **`WAIT_S` stays the name, at 40 s.** It's still the fixed loading time inside every lift link, and queues add to it (busyness-queues). The tracks' median from reaching a lift's bottom to riding is 0.5–1.4 minutes, loading included.
- **Rename `LIFTS_PER_HOUR` to `CAPACITY_PER_SKIER`.** At 5.4 it's no longer rides per skier an hour: the tracks show about 2.2. It's lift capacity per skier on the hill, a tuned ratio. Keeping the old name would mislead.
  - **The value:** tuned against the tracked queue KPIs (90th-percentile wait, share waiting 5 minutes or more). The best fit was about 0.6 of today's skiers for Grandvalira and 0.7 for Les Trois Vallées, so 0.65 overall, which is 3.5 ÷ 0.65 ≈ 5.4. Tignes–Val d'Isère was held out to check it.
- **`MODEL_VERSION` 4 → 5.** Structure files now hold different times, and the fingerprint doesn't cover `params.py`.
- **The calibration scripts become prototypes.** The tracked-day reader (`observed/`), the queue analysis and the KPI scripts move to `prototypes/observed/`. They're exploratory, with no tests. They read the owner's private data under `data/` (git-ignored) and write only aggregates. Decision 018 records how to rerun them.

## Risks / Trade-offs

- **[One rider, mostly typical weeks]** → The pace is one strong rider's, so it may run fast for the average skier, which would make laps short and queues long. The tuned population matches typical days. Decision 018 states both, and whether to model a typical or a peak day stays open.
- **[Morning observations regress]** → At 0.65 of today's skiers, village lifts load lower in the morning (in the trial, one recalled-as-full lift fell from 0.93× to 0.50×). The affected tests stay marked as known failures, with figures. Settling typical against peak day may restore them.
- **[The held-out domain is still busier than tracked]** → Its 90th-percentile wait is about 6 minutes, against 3 tracked, with queues concentrated at valley lifts. That's the lapping rule (the next change), not pace. Population isn't tuned further to hide it.
- **[Commuting shifts]** → Slower times lengthen every route, so the gravity model (`DECAY_MIN` = 60) sends commuters to nearer sectors. Not re-tuned here; watched in the maps.
- **[Observation tests change]** → The riding-down test passes. The trial had the home-run test failing narrowly (42nd of 151); after the rebuild it passes at 24th. The trial left out route effort on runs; whether that explains the difference is untested.
- **[A fitted domain misses its queue target]** → After the rebuild, Grandvalira's 90th-percentile wait is 5.1 minutes (target 2–5) and 16% of boardings wait 5 minutes or more (target under 10%), from four lifts around one hub. 0.65 is a compromise between its best fit (0.6) and Les Trois Vallées' (0.7). Population is not re-tuned here: the lapping change moves where queues form, so it is tuned once, after that.

## Migration Plan

- **Rollout:**
  1. Change the parameters and pipeline.
  2. Bump `MODEL_VERSION`.
  3. Rebuild the four test domains and copy them into the fixtures.
  4. Regenerate the hand-made test networks.
  5. Update the tests that depend on times.
  6. Render the before and after maps, and recheck the KPIs.
- **Production:** the next pipeline run rebuilds every domain once.
- **Rollback:** revert the change and rebuild.

## Open Questions

- **Typical day or peak day for the overlay?** It changes only the value of `CAPACITY_PER_SKIER`, not the approach. To be settled with the project owner before the lapping change re-tunes population.

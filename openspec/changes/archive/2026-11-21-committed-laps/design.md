# Design

## Context

- **How skiers move now:** `busyness-engine/src/simulate.js` moves fractional skier flows, grouped by village and purpose (lapping, going home, or heading for sector s), over the network one minute at a time.
  - Lapping skiers split at every junction by `pulls` (`laps.js`).
  - Commuters and skiers going home follow route trees (`trees`), refreshed every 15 minutes with current waits.
  - At 15:00 (`HOME_H`), `goHome` turns everyone for home.
- **The prototype:** built in the session scratchpad on the committed engine. Its `simulate.js` is at `scratchpad/commit9/busyness-engine/src/simulate.js`, with its settings in `params.json` beside it. Its results are in proposal.md. This design takes its structure, with the changes noted below.

## Goals / Non-Goals

**Goals:**
- Lapping that matches the tracks without per-lift fitting:
  - stay at height;
  - switch sector about as often as the owner does;
  - quiet valley lifts by day;
  - short day queues.
- An evening that spreads and gets people home.
- Run time back near today's: Les Trois Vallées in about 15 s in Node.

**Non-Goals:**
- **Goals to other sectors, side-tracking, lunch and the morning.** The morning observations stay open.
- **Different home-by times by village or by distance from home.**
- **Changes to the structure pipeline or to sectors.**

## Decisions

- **Committed laps as scheduled arrivals.**
  - **Choosing:** when lapping skiers stand at a junction, they're split across the lifts they consider by appeal.
  - **Arriving:** each share is placed straight into a per-lift arrival ring (lift × village, by the step it arrives), and added to that lift's queue at the start of that step.
  - **Counting traffic:** departures are tallied by (ability, target lift, junction) within each view window, and spread along their route's links when flushed: at each choice refresh, at 15:00 and at the end.
  - **Alternative considered:** a cohort per target lift, travelling link by link as commuters do. That multiplies the cohort count by the number of lifts (about 130 in the biggest domain): too much memory and time.
  - **Cost:** a run's traffic is counted in the window the skier set off in, not the exact minute they passed. Over windows of 1.5–3.5 hours that's immaterial.
- **What each junction offers.**
  - **Routes:** worked out once per ability, by reverse quickest routes to each lift's bottom over runs and walks only. Times are as each group feels them.
  - **Per junction:** the lifts on offer are listed on first use and cached. They keep the static part of appeal (capacity, altitude factor, the time to get there) and the physical travel time.
  - **Refresh:** the queue part is refreshed with the lap choices every 5 minutes (`PULL_MIN`).
  - **Fallback:** a junction with no lift on offer falls back to junction pulls.
- **A queue minute counts as a travel minute.** Appeal is multiplied by e ^ (−wait ÷ `LAP_TAU_MIN`). The prototype first kept the old queue factor, 1 + wait ÷ 10 minutes. That made a 25-minute queue for a drag cheaper than 15 minutes of skiing to another lift, and gave top drags 25-minute queues. Junction pulls use the same exponential, so `QUEUE_TOLERANCE_MIN` is removed.
- **`LAP_TAU_MIN` = 20 to start, tuned once.** The two values tried compare like this:

  | | 10 minutes | 20 minutes |
  |---|---|---|
  | Longest day queues (top drags and a top gondola) | 16–29 min | 7 min |
  | Tracks' stay-at-height and sector-switch figures | similar | similar |

  Task 3.3 tunes it on the tracks' stay-at-height and sector figures, not on queues. It's one global value.
- **Home-by time, per skier, as a hazard.** At a lap choice at time t from junction n, the share heading home is (F(x) − F(x − 20 min)) ÷ (1 − F(x − 20 min)), where:
  - F is the home-by distribution;
  - x = t + the time home from n + the margin.

  It approximates "the skiers whose time came within reach since their last choice", without carrying each skier's home-by time. The first prototype used a village-wide quota instead. It sent far-away skiers home late (16–19% of one village's skiers home at 15:45, against 50% wanting to be), so it was rejected.
- **The time home is per village, worked out with current waits** at the evening pace (intermediate feel), whenever the home routes are refreshed (every 15 minutes from 12:00). Without waits, skiers misjudged a 41-minute evening queue and got home late.
- **The afternoon pull home uses the same times.** From 12:00, appeal is multiplied by e ^ (−the time home from the lift's bottom ÷ `LAP_TAU_MIN`). This is applied per village at the moment of choice, over the junction's cached list. The tracks support it: the owner's median distance from the day's end point falls from about 3 km to 1.2 km between 13:00 and 15:00. Switching it on and off was the test: it removed one domain's 21–24-minute evening queue, made of skiers returning from the far side.
- **Keep `ALT_RATIO`.** Switching it off barely changed committed laps (1 vs 2), but it's the hook for weather scenarios planned later, where the preference reverses. Task 2.4 records the switch-off figures in decision 019.
- **Times of day:**
  - lifts close at 16:30 (`CLOSE_H`), after which `goHome` runs, as it does today;
  - the simulation runs to 17:30;
  - the evening view covers 15:00–17:00, and the report adds the share home by 16:30 and 17:00.

  `HOME_H` stays as the start of the evening view and the day-rate snapshot.
- **Run time.** The prototype doubled Les Trois Vallées' time, from 13 to 28 s. Likely costs:
  - one reverse quickest-route search per ability and lift;
  - per-village home-time searches every 15 minutes;
  - the per-choice weighting.

  Task 2.3 profiles before optimising. Likely fixes are sharing one route search per lift across abilities, refreshing home times less often, or bounding searches at 45 minutes.

## Risks / Trade-offs

- **[Queues drop below the tracks]** → With the drift gone, no day queue is over 7 minutes, while the tracks show about 5% of boardings waiting 5 minutes or more. The population is re-tuned in task 3.2, fitted on two domains with the third held out as before. It will probably settle above 0.65 of the original.
- **[One domain's stay-at-height figures are off]** → Serre Chevalier is at 45% within 150 m (tracks about 60%), with 31% of next rides in another sector (tracks 17–24%). Recorded as open if tuning `LAP_TAU_MIN` doesn't close it. It isn't tuned per domain.
- **[Valley-to-mid lifts go quiet]** → In the prototype, some lifts from valley bases are near empty by day. The owner remembers one such base as quiet, which supports it. The others are recorded for the owner to check, not tuned.
- **[Evening levels fall]** → The same homeward skiers now spread over 2 hours, so ride-down rates per hour fall. The observation tests still pass with the per-skier rule and the pull home.
- **[Memory]** → The arrival ring is (45 min × 3 ÷ step) slots × lifts × villages. For the biggest domain that's about 140 × 130 × 25 values, small next to the existing ring.

## Migration Plan

An engine change. `params.json` changes the fingerprint, so every domain rebuilds once. Rollback is reverting the change.

## Open Questions

- **Do valley-to-mid lifts really empty by day?** Tracked school-holiday days from one domain, which the owner is retrieving from an old phone, would test this and the population at a busier time. Neither changes this design.

# Proposal

## Why

Two problems remain after measured pace (decision 018), and the owner's tracks point at both.

- **Lapping skiers drift down to valley lifts.** They choose at every junction, with no idea where they are heading, and every junction offers a way down. Once at a valley lift with no way round, they can only queue. Measured pace and population cut the worst day queues (209 to 70 minutes at one valley gondola), but those lifts still run full by day, which the owner's observations contradict. In the tracks, the next lift starts at about the same height as the last (60% within 150 m), and valley lifts are ridden once, to get somewhere.
- **Everyone turns for home at 15:00 sharp, from wherever they are.** The tracks show last lifts spread from about 14:00 to 16:15, a short final approach, and an afternoon spent nearer home: on full days the median distance from the day's end point is about 3 km all morning, 2.2 km at 14:00 and 1.2 km at 15:00.

Prototypes of the replacements, on the committed engine, fixed both:
- valley lifts are quiet by day;
- no day queue is over 7 minutes;
- 4–10% of skiers aren't home by 16:30, against 11–27% now;
- every observation test that isn't a known failure passes.

## What Changes

- **Committed laps.** A lapping skier picks their next lift from those they can reach on skis, then skis there without re-deciding and joins its queue.
  - The choice weighs each lift's capacity and its altitude factor, discounted by e for every 20 minutes (`LAP_TAU_MIN`) of getting there plus its current queue, so a minute queueing counts as a minute travelling.
  - Run traffic is counted along the chosen route.
  - Junction pulls stay for finding sectors, and as a fallback where no lift can be reached on skis.
- **Queues repel through time, not a factor.** The fixed queue factor (`QUEUE_TOLERANCE_MIN`) no longer sets lapping choices.
- **Home-by times replace the 15:00 turn.** Each skier has a time they want to be home by, spread across skiers (`HOME_BY_MEAN_H` 15:45, `HOME_BY_SD_H` 30 minutes, from the tracks).
  - From 12:00 (`HOME_FROM_H`), a skier heads home at their next lap choice once their route home, at the evening pace with current queues and a 10-minute margin (`HOME_MARGIN_MIN`), no longer fits before that time.
  - Lifts close at 16:30 (`CLOSE_H`), and anyone still out then heads home.
  - The day runs to 17:30 (`EVENING_TO_H`).
- **An afternoon pull home.** From 12:00, a lap's appeal also falls by e for every 20 minutes its lift is from home.
- **The evening view covers 15:00–17:00** (`EVENING_VIEW_TO_H`), the spread-out homeward wave.
- **The population is re-tuned** against the tracked queues once this is in, as decision 018 planned.
- **A new decision record (019)** gives the evidence, including what the prototypes rejected:
  - junction pulls with a fitted multiplier per lift, which fit by construction;
  - goals in other sectors, which overshoot sector switching and funnel skiers through small lifts;
  - lap value as vertical per minute, which overloads big lifts;
  - a village-wide departure quota, which sends far-away skiers home late.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `busyness-laps`: "Skiers split at junctions by pull" is limited to finding sectors and the fallback. "Skiers favour higher areas by day" applies to a lift's appeal. New requirements: "Lapping skiers choose their next lift" and "Which lifts a lapping skier considers".
- `busyness-day-simulation`:
  - "Skiers lap by pull" is replaced by "Skiers commit to their next lift".
  - "Everyone heads home at the end of the day" is replaced by "Skiers head home in time" and "Lifts close".
  - New requirement: "Lapping skiers keep nearer home in the afternoon".
- `busyness-queues`: "Queues repel lapping skiers" and "Queues are seen ahead" work through time.
- `busyness-views`: "Evening rush view" covers 15:00–17:00.
- `busyness-commuting`: "Trips start and end where people are". The trip home starts when the skier heads home, not at 15:00.

## Impact

- **Engine (`busyness-engine/`):**
  - `simulate.js`: committed laps, home-by times, and the evening.
  - `laps.js`: pulls stay, for sectors and the fallback.
  - `params.json`: new constants. `QUEUE_TOLERANCE_MIN` stays for routes' feel only if still used, and is otherwise removed.
  - Tests.
- **Run time:** the prototype runs Les Trois Vallées in 28 s, against 13 s now. The change must bring it back to about today's, or the browser target slips.
- **Results:**
  - **Day:** valley lifts fall from full to about half by day, and top lifts gain. The longest day queues fall from 70 minutes to under 10.
  - **Evening:** the view's level falls, since the same skiers spread over 2 hours instead of 1.5.
  - **Population:** re-tuning it raises queues back towards the tracked levels.
- **Docs:**
  - decision 019 (new) and decision 006;
  - known issues 18 and 22, which close or change, and item 8;
  - `docs/modelling-review.md`, once the owner has finished editing it.
- **No change to the structure pipeline.** Sectors still come from junction pulls.

# busyness-laps Specification

## Purpose
Estimate where skiers who stay in their own area go: from each lift's top, down the runs, to the next lift. Rationale and examples: [decision 004](../../../docs/decisions/004-busyness-from-lift-capacity.md) and [decision 006](../../../docs/decisions/006-laps-flow.md).

## Requirements

### Requirement: Every lift runs at capacity
Each lift SHALL carry up to its capacity: its recorded capacity or, where that's missing or implausible, the estimate from busyness-lift-estimates. It SHALL carry only the skiers who reach it (busyness-day-simulation), so a lift may run below capacity. The lift SHALL record which capacity it uses.

#### Scenario: A chairlift with no recorded capacity
- **WHEN** a chairlift has no capacity in the data but records its seats
- **THEN** it carries up to the estimate for its seats
- **AND** its capacity source is `seats`

#### Scenario: A lift few skiers reach
- **WHEN** 300 skiers an hour reach a 2,000-an-hour chairlift
- **THEN** it carries 300 an hour, 15% of its capacity

### Requirement: Skiers split at junctions by pull
Where junction pulls apply (finding sectors, and lapping skiers at a junction from which no lift can be reached on skis: busyness-day-simulation), skiers SHALL divide between the options in proportion to each option's pull:
- a lift: its capacity ÷ 800 (`LIFT_PULL`), divided by its queue factor (busyness-queues);
- a run: the pull of the lifts it leads to, averaged by how many skiers reach each, times how pleasant the way there is: the lower of the run's own weight and the easiest way on beyond it. A run's own weight is its grade's weight (`GRADE_PULL`: green and blue 1.0, red 0.8, black 0.4, ungraded 0.7) × its gradient factor (average under 6% ×0.35, under 10% ×0.7, over 45% ×0.6). A run that leads to no lift takes the domain's typical lift pull;
- a walking link: as a run of weight 1, or of the near-flat weight (0.35) where it climbs;
- a nursery lift or slope: as a lift or run, times 0.05 (`NURSERY_PULL`), a last resort;
- a ride down: none.

Skiers SHALL keep skiing down until a lift takes them.

#### Scenario: A big lift beside two runs
- **WHEN** a junction offers a 2,000-an-hour chairlift with no queue and two blue runs of ordinary gradient, each leading only to another 2,000-an-hour chairlift with no queue
- **THEN** each run pulls as much as the chairlift at hand, 2.5, and each option takes a third of the skiers

#### Scenario: The same lift with a queue
- **WHEN** the chairlift at hand has a 10-minute queue
- **THEN** its pull falls to 2.5 ÷ √e, about 1.52, and it takes about 23% of the skiers

#### Scenario: A run that ends at a queue
- **WHEN** one of the two blue runs leads only to a lift with a 10-minute queue
- **THEN** that run's pull falls to 2.5 ÷ √e, about 1.52

#### Scenario: A bigger lift a short run away
- **WHEN** a junction offers a 1,600-an-hour chairlift and a short blue run leading only to a 4,000-an-hour chairlift, neither with a queue
- **THEN** the run pulls 5.0 against the chairlift's 2.0, and takes 5 / 7 of the skiers

#### Scenario: A long black on the only way to a big lift
- **WHEN** the run to the 4,000-an-hour chairlift is a long black (weight 0.4) instead
- **THEN** it pulls 2.0, the same as the 1,600-an-hour chairlift at hand

#### Scenario: A black beside an easier way
- **WHEN** a blue run leads to a junction from which both a long black and a blue lead on to the same lift
- **THEN** the blue run counts as fully pleasant: the black doesn't lower its pull

#### Scenario: A walk to a nearby lift
- **WHEN** a 2,500-an-hour gondola's bottom offers the gondola and a level walk to a 1,500-an-hour funicular's bottom, neither with a queue
- **THEN** the gondola takes 3.125 / (3.125 + 1.875) of the skiers there, and the walk the rest

#### Scenario: A walk uphill
- **WHEN** the walk to the funicular climbs
- **THEN** it pulls 0.35 × 1.875

#### Scenario: A near-flat run
- **WHEN** a run averages under 6% gradient
- **THEN** its weight is 0.35 of a normal run of its grade

### Requirement: Skiers favour higher areas by day
A lift's appeal for lapping skiers ("Lapping skiers choose their next lift"), and its pull where junction pulls apply to them, SHALL be multiplied by its altitude factor, `ALT_RATIO` ^ (h − 0.5), where h is the height of its bottom station within the domain's range of lift bottoms (0 lowest, 1 highest) and `ALT_RATIO` = 2. The factor SHALL NOT apply to routes or to finding sectors.

#### Scenario: Two equal lifts at different heights
- **WHEN** a junction offers two 2,000-an-hour chairlifts, one at the domain's highest lift bottom and one at its lowest
- **THEN** the higher takes 2 / 3 of the lifts' share of skiers, and the lower 1 / 3

#### Scenario: Two runs to lifts at different heights
- **WHEN** at a junction where junction pulls apply, two equal blue runs lead one only to the domain's highest lift bottom and the other only to its lowest
- **THEN** the run to the higher lift takes 2 / 3 of the skiers

#### Scenario: Two lifts at different heights, a run away
- **WHEN** a lapping skier can reach two 2,000-an-hour chairlifts in the same time with no queues, one at the domain's highest lift bottom and one at its lowest
- **THEN** 2 / 3 of the skiers choose the higher one

#### Scenario: A low resort
- **WHEN** a domain's lift bottoms range from 600 m to 1,200 m
- **THEN** a lift starting at 1,200 m has the highest factor, as a lift starting at 3,000 m does in a domain whose lift bottoms top out there

#### Scenario: Sectors are unchanged
- **WHEN** sectors are found for a domain
- **THEN** they use pulls without the altitude factor

### Requirement: Short blacks count more like reds
A black's grade weight SHALL depend on its committed length: the black skied from its top before the next way out (an easier run, a lift or a walk), taking the shortest. Up to 300 m (`BLACK_SHORT_M`) it SHALL take the red weight. From 1,000 m (`BLACK_LONG_M`) it SHALL take the black weight. In between, it SHALL blend linearly. The rule SHALL apply to the lap pull and to each ability group's route weights, but NOT to end-of-day conditions (see busyness-commuting).

#### Scenario: A short black with a way out
- **WHEN** a black reaches a junction with an easier run 250 m from its top
- **THEN** it takes the red weight

#### Scenario: A black part-way between
- **WHEN** a black's committed length is 650 m
- **THEN** its weight is halfway between the red and black weights

#### Scenario: A long black with no way out
- **WHEN** a black has 1,200 m from its top before any way out
- **THEN** it takes the full black weight

#### Scenario: A short black at the end of the day
- **WHEN** a skier going home weighs a black whose committed length is 250 m
- **THEN** its ability weight is the red one
- **AND** its end-of-day penalty is the full black one

### Requirement: Flat runs are slow
A near-flat run, skated or poled along, SHALL be slow and feel slower. It SHALL take no less than its length ÷ 3.3 m/s (`RUN_FLOOR_MS`), whatever its small drop (busyness-network, "Link times from measured pace"). A run averaging under 6% SHALL also feel 1.4 times as long to routes and lap choices (route effort). So skiers avoid flat runs where they have another way.

#### Scenario: A very flat run
- **WHEN** a blue run drops 30 m over 1,000 m, an average of 3%
- **THEN** it takes 1,000 m ÷ 3.3 m/s × 1.4, about 424 s, not 1.5 s × 30 m = 45 s

#### Scenario: A flat way round and a proper run
- **WHEN** two runs of 1,000 m lead to the same lift, one averaging 3% and one 20%
- **THEN** the flat one feels about 424 s and the 20% one about 303 s, so routes and lap choices favour the 20% run

### Requirement: Lapping skiers choose their next lift
A lapping skier at a junction SHALL choose their next lift among the lifts they consider, dividing in proportion to each lift's appeal: its capacity ÷ 800 (`LIFT_PULL`) × its altitude factor × e ^ (−(the time to get there + its current wait) ÷ 20 minutes (`LAP_TAU_MIN`)). The time to get there SHALL be as the skier's ability group feels it.

#### Scenario: Two equal lifts, one further away
- **WHEN** a lapping skier can reach two 2,000-an-hour chairlifts at the same height with no queues, one at hand and one 20 minutes away
- **THEN** e / (1 + e), about 73%, choose the one at hand

#### Scenario: A queue counts like the time to get there
- **WHEN** the chairlift at hand has a 20-minute queue and the other, 20 minutes away, has none
- **THEN** each takes half the skiers

#### Scenario: A bigger lift further away
- **WHEN** a lapping skier can reach a 1,500-an-hour chairlift at hand and a 3,000-an-hour gondola 10 minutes away, at the same height and with no queues
- **THEN** 1 / (1 + 2 / √e), about 45%, choose the chairlift

#### Scenario: A black on the only way
- **WHEN** the only way to a lift is a long black
- **THEN** cautious skiers, for whom the black feels several times as long, rarely choose that lift, and strong skiers choose it nearly as often as if the way were blue

### Requirement: Which lifts a lapping skier considers
A lapping skier SHALL consider the lifts they can reach on skis (runs and walks only) within 45 minutes (`LAP_MAX_MIN`), at most the 15 (`LAP_K`) most appealing before queues. Nursery lifts SHALL NOT be considered. Where no lift can be considered, lapping skiers SHALL divide by junction pulls.

#### Scenario: A lift only reachable by another lift
- **WHEN** a lift can only be reached by riding another lift first
- **THEN** a lapping skier doesn't consider it until they are where they can ski to it

#### Scenario: No lift within reach on skis
- **WHEN** no lift can be reached on skis from a junction
- **THEN** lapping skiers there divide by junction pulls

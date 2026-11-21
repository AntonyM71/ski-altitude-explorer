# busyness-day-simulation Specification

## Purpose
Simulate a domain's ski day minute by minute, with every skier conserved, so lift loads, queues and run traffic come from where skiers actually are rather than from fixed releases at lift tops.

## Requirements

### Requirement: Skiers are conserved
The simulation SHALL track every skier from the time they leave their village until they are home. A lift SHALL let off at its top only skiers who rode it, and a run, walk or lift SHALL pass on exactly the skiers who entered it, after its travel time.

#### Scenario: A lift nobody reaches
- **WHEN** no skier ever arrives at a lift's bottom
- **THEN** the lift carries nobody and nobody comes off its top

#### Scenario: Counting skiers
- **WHEN** the simulation is at any minute of the day
- **THEN** the skiers at villages, waiting at lifts, riding and skiing add up to the domain's population

### Requirement: Lifts load from their queue
Each minute, a lift SHALL board the skiers waiting at its bottom, up to its capacity for the minute (capacity ÷ 60). Skiers who can't board SHALL wait, and are the lift's queue. Boarding SHALL be shared evenly across the skiers waiting, whoever they are.

#### Scenario: Fewer waiting than the lift can carry
- **WHEN** 10 skiers are waiting at a 1,200-an-hour chairlift
- **THEN** all 10 board that minute, and there is no queue

#### Scenario: More waiting than the lift can carry
- **WHEN** 50 skiers are waiting at a 1,200-an-hour chairlift
- **THEN** 20 board that minute and 30 stay in the queue

### Requirement: Travel takes time
A skier SHALL take a link's time to cross it: a lift's ride time, a run's time at its grade and gradient, or a walk's time. They SHALL reach the junction at its far end only then.

#### Scenario: A long run
- **WHEN** skiers set off down a run that takes 6 minutes
- **THEN** they reach its bottom 6 minutes later

### Requirement: Skiers leave their villages in the morning
Each village's skiers SHALL appear at its stations evenly over the hour from 09:00 (`START_H` = 9, `ARRIVE_MIN` = 60), in proportion to each station's lift capacity. Lapping locals SHALL then choose by pull, and commuters SHALL set off by route for their destination sector.

#### Scenario: A village with two stations
- **WHEN** a village has two stations, one with twice the lift capacity of the other
- **THEN** two-thirds of its skiers appear at the bigger one, spread evenly over 09:00–10:00

### Requirement: Routes see the current queues
Routes for commuters and skiers heading home SHALL be worked out again at least every 15 minutes (`REROUTE_MIN` = 15), with each lift's current wait in its time.

#### Scenario: A queue builds on the quick way
- **WHEN** a lift on the quickest route builds a 20-minute queue
- **THEN** routes worked out after that take another way where one is quicker

### Requirement: The middle of the day settles
Between the morning and the evening, the simulation SHALL reach a settled state: each link's traffic over 11:00–12:45 and 12:45–14:30 SHALL agree to within 10% for links carrying at least 100 skiers an hour. The engine SHALL report the links that don't.

#### Scenario: A settled domain
- **WHEN** the simulation runs on a domain with no traps
- **THEN** busy links carry about the same traffic in the first and second halves of the day window

#### Scenario: A trap
- **WHEN** skiers can reach a group of lifts but not leave it
- **THEN** the queues there keep growing through the day, and the engine lists those lifts as unsettled

### Requirement: The same result every time
The simulation SHALL give the same result every time the engine runs on the same structure and parameters. Any random variation in routes SHALL come from the seeded sequence (`SEED`).

#### Scenario: Running twice
- **WHEN** the engine runs twice on the same structure file
- **THEN** every link's traffic and every lift's wait are identical

### Requirement: Skiers commit to their next lift
A skier who is lapping SHALL choose their next lift wherever they are at a junction (busyness-laps, "Lapping skiers choose their next lift"), with each lift's current wait, then ski there by their ability group's route, without choosing again on the way, and join its queue when they arrive. The traffic SHALL count on each run and walk of the route. A commuter who reaches their destination sector SHALL lap from there.

#### Scenario: Skiing past a junction
- **WHEN** a lapping skier on the way to their chosen lift passes a junction with another lift
- **THEN** they ski on to their chosen lift

#### Scenario: Traffic on the way
- **WHEN** 100 lapping skiers an hour choose a lift two runs away
- **THEN** both runs carry those 100 an hour

#### Scenario: Arriving at a queue
- **WHEN** a lapping skier arrives at their chosen lift and it has a queue
- **THEN** they join the queue

### Requirement: Skiers head home in time
Each skier SHALL have a home-by time: normally distributed across a village's skiers, mean 15:45 (`HOME_BY_MEAN_H`), standard deviation 30 minutes (`HOME_BY_SD_H`). From 12:00 (`HOME_FROM_H`), a lapping skier choosing their next lift SHALL instead head home by route (busyness-commuting) once their route home, at the evening pace with current waits plus 10 minutes (`HOME_MARGIN_MIN`), no longer fits before it. Their previous choice counts as about 20 minutes earlier (`HOME_LAP_MIN`).

#### Scenario: Two skiers at different distances from home
- **WHEN** two skiers from the same village with the same home-by time choose their next lift at 15:00, one 40 minutes from home and one 10 minutes away
- **THEN** the one 40 minutes away is likelier to head home now

#### Scenario: Departures spread over the afternoon
- **WHEN** a village's skiers ski all day near home
- **THEN** most head home between about 15:00 and 16:30, not all at once

### Requirement: Lifts close
At 16:30 (`CLOSE_H`), every skier still out SHALL head home from wherever they are, and skiers waiting at a lift SHALL stay in the queue only if that lift is on their way home. The simulation SHALL run to 17:30 (`EVENING_TO_H`) and report the share of the population home by 16:30 and by 17:00.

#### Scenario: Still lapping at closing
- **WHEN** a skier is still lapping at 16:30
- **THEN** they head home from where they are, including any lifts back over

#### Scenario: Home by a fixed time
- **WHEN** the simulation reaches 16:30 and 17:00
- **THEN** it reports the share of the population home by each

### Requirement: Lapping skiers keep nearer home in the afternoon
From 12:00 (`HOME_FROM_H`), a lift's appeal to a lapping skier SHALL also be multiplied by e ^ (−the time home from the lift's bottom ÷ 20 minutes (`LAP_TAU_MIN`)), at the evening pace with current waits.

#### Scenario: Two equal lifts at different distances from home
- **WHEN** at 13:00 a lapping skier can reach two 2,000-an-hour chairlifts at the same height in the same time with no queues, one 10 minutes from their home and one 30 minutes from it
- **THEN** e / (1 + e), about 73%, choose the one nearer home

#### Scenario: The morning
- **WHEN** the same skier chooses at 11:00
- **THEN** each lift takes half

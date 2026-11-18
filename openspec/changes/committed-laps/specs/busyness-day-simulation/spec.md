# Spec Delta

## REMOVED Requirements

### Requirement: Skiers lap by pull
**Reason**: Choosing at every junction, with no idea where they are heading, lets lapping skiers drift down to valley lifts that have no way round, where they can only queue. Replaced by "Skiers commit to their next lift".
**Migration**: Lapping skiers choose a lift and ski to it. Junction pulls remain for finding sectors and as a fallback (busyness-laps).

### Requirement: Everyone heads home at the end of the day
**Reason**: Turning everyone for home at 15:00 from wherever they are leaves skiers far from home late, and doesn't match the tracked spread of last lifts (about 14:00 to 16:15). Replaced by "Skiers head home in time".
**Migration**: Each skier heads home at a lap choice once their route home no longer fits their home-by time. Lifts close at 16:30 (`CLOSE_H`).

## ADDED Requirements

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

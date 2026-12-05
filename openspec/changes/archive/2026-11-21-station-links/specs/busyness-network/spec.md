# Spec Delta

## ADDED Requirements

### Requirement: Pace on links between lift stations
A link from a lift's top or bottom to another lift's bottom SHALL be walked, at its length ÷ 1 m/s (`WALK_SPEED`), where it leads to a gondola, cable car or funicular, whose cabins are boarded with skis off, or climbs more than 10 m (`SKATE_RISE_M`). Otherwise it SHALL be skated or poled along at a near-flat run's pace (busyness-laps, "Flat runs are slow"). Either way it SHALL take at least 30 s (`WALK_S`).

#### Scenario: Skating to a chairlift
- **WHEN** a link runs 400 m over level snow to a chairlift's bottom
- **THEN** it takes 400 m ÷ 3.3 m/s × 1.4, about 170 s

#### Scenario: Walking to a gondola
- **WHEN** the same link leads the other way, to a gondola's bottom
- **THEN** it takes 400 m ÷ 1 m/s = 400 s

#### Scenario: Uphill to a chairlift
- **WHEN** a link to a chairlift's bottom is 184 m long and climbs 15 m
- **THEN** it is walked, in 184 s

#### Scenario: A very short skate
- **WHEN** a link to a chairlift's bottom is 40 m over level snow
- **THEN** it takes 30 s

## MODIFIED Requirements

### Requirement: Walking links at lift stations
A lift's top SHALL link to every run starting within 150 m (`LIFT_TOP_M`) and between 150 m below and 30 m above it. Every run ending within 100 m (`LIFT_BOTTOM_M`) and between 30 m below and 60 m above a lift's bottom SHALL link to it. Each of these walking links SHALL take 30 s (`WALK_S`). A lift's top or bottom SHALL also link to another lift's bottom within 250 m (`LIFT_WALK_M`) and 30 m of height (`LIFT_WALK_RISE_M`), or within 500 m (`LIFT_LEVEL_WALK_M`) and 10 m of height (`LIFT_LEVEL_RISE_M`), where runs and walks don't already lead from one to the other. These links take their time from "Pace on links between lift stations". No walking link SHALL lead to a lift's top.

#### Scenario: A run starting just below a lift's top
- **WHEN** a run starts 120 m from a lift's top and 40 m lower
- **THEN** skiers can walk from the lift's top to the run, in 30 s

#### Scenario: Two lift bottoms a short walk apart
- **WHEN** two lifts' bottom stations are 184 m apart and 15 m different in height, with no run between them
- **THEN** skiers can go between them either way

#### Scenario: A lift's top near another lift's bottom
- **WHEN** a lift's top is 161 m from another lift's bottom and 6 m lower, with no run between them
- **THEN** skiers can walk from the top to the other lift's bottom, but not the other way

#### Scenario: A run already joins them
- **WHEN** a lift's top is 200 m from another lift's bottom, and a run leads from one to the other
- **THEN** no walking link is added: skiers ski it

#### Scenario: Lift bottoms too far apart
- **WHEN** two lifts' bottom stations are 300 m apart and 25 m different in height
- **THEN** they aren't linked

#### Scenario: Level lift bottoms further apart
- **WHEN** two lifts' bottom stations are 400 m apart and 6 m different in height, with no run between them
- **THEN** skiers can go between them either way

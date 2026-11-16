# Spec Delta

## ADDED Requirements

### Requirement: Link times from measured pace
A run link SHALL take the greater of 1.5 s per metre of drop (`RUN_S_PER_M`) and its length ÷ 3.3 m/s (`RUN_FLOOR_MS`), short stops included, times its gradient's route effort. A lift link SHALL take its ride time × 1.5 (`LIFT_RIDE_FACTOR`), plus a fixed loading time of 40 s (`WAIT_S`). A run's time SHALL NOT depend on its grade. Walking links keep their own times.

#### Scenario: A steep run and a gentle run with the same drop
- **WHEN** two runs each drop 300 m, one over 1,000 m of length and one over 1,200 m
- **THEN** each takes 1.5 s × 300 m = 450 s before route effort, more than 1,000 m or 1,200 m at 3.3 m/s (303 s and 364 s)

#### Scenario: A near-flat run
- **WHEN** a run drops 20 m over 1,000 m
- **THEN** it takes 1,000 m ÷ 3.3 m/s, about 303 s, before route effort, not 1.5 s × 20 m

#### Scenario: A red and a blue with the same drop and length
- **WHEN** a red and a blue each drop 200 m over 1,000 m
- **THEN** they take the same time

#### Scenario: A lift with a five-minute ride
- **WHEN** a lift's ride time is 300 s
- **THEN** its link takes 300 s × 1.5 + 40 s = 490 s

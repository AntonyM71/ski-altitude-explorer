# busyness-queues Specification

## Purpose
Make lifts limit the flow of skiers: queues form where more skiers arrive than a lift's capacity, and lapping skiers and commuters avoid long queues, at the lift and before they reach it. Rationale: decision 015.

## Requirements

### Requirement: Waits from overload
A lift's queue SHALL be the skiers waiting at its bottom (busyness-day-simulation), and its wait SHALL be the time to board them: the queue ÷ its capacity, on top of the fixed loading time (`WAIT_S`). A queue SHALL grow while more skiers arrive than the lift carries, and shrink when fewer do. A lift with room SHALL have no wait beyond loading.

#### Scenario: A lift with an alternative beside it
- **WHEN** skiers at a junction can take either of two lifts, and more arrive at one than it carries
- **THEN** its queue grows, it pulls less, and more skiers take the other until arrivals and boarding balance

#### Scenario: A lift with no alternative
- **WHEN** the only way on from a junction is a lift, and more skiers arrive than it carries
- **THEN** its queue grows until fewer skiers reach it, as skiers elsewhere avoid the runs that lead to it

#### Scenario: A lift with room
- **WHEN** fewer skiers arrive at a lift than its capacity
- **THEN** it has no wait beyond the fixed loading time

#### Scenario: Reading a wait
- **WHEN** 300 skiers are waiting at a 1,800-an-hour chairlift
- **THEN** its wait is 10 minutes beyond loading

### Requirement: Queues repel lapping skiers
A lift's current wait beyond the fixed loading time SHALL count against it in lapping skiers' choice as time does: its appeal SHALL be multiplied by e ^ (−the wait ÷ 20 minutes (`LAP_TAU_MIN`)) (busyness-laps). Where junction pulls apply, a lift's pull SHALL be divided by the same factor's inverse, e ^ (the wait ÷ `LAP_TAU_MIN`).

#### Scenario: Two equal lifts, one with a queue
- **WHEN** a lapping skier can reach two 2,000-an-hour chairlifts in the same time, one with a 20-minute queue and one with none
- **THEN** the one with the queue takes 1 / (1 + e), about 27%, and the other the rest

### Requirement: Queues are seen ahead
Lapping skiers SHALL weigh a lift's current queue when they choose it, wherever it is, so they avoid a long queue before they set off towards it. Where junction pulls apply, a run's pull SHALL carry the queues of the lifts it leads to, through their pull.

#### Scenario: Two runs to different lifts
- **WHEN** a lapping skier can reach two equal lifts 10 minutes away, one with a 20-minute queue and one with none
- **THEN** about 27% set off towards the one with the queue, and the rest towards the other

### Requirement: Queues repel commuters
A lift's route time for commuters and people going home SHALL include its current wait when their routes are worked out (busyness-day-simulation).

#### Scenario: A queue on the quick way
- **WHEN** the quickest route crosses a lift with a 15-minute queue, and another route is 10 minutes slower without it
- **THEN** commuters routed while the queue lasts take the other route

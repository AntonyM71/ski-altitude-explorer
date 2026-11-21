# Spec Delta

## MODIFIED Requirements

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

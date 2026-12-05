# Spec Delta

## MODIFIED Requirements

### Requirement: Flat runs are slow
A near-flat run, skated or poled along, SHALL be slow and feel slower. It SHALL take no less than its length ÷ 3.3 m/s (`RUN_FLOOR_MS`), whatever its small drop (busyness-network, "Link times from measured pace"). A run averaging under 6% SHALL also feel 1.4 times as long to routes and lap choices (route effort). So skiers avoid flat runs where they have another way.

#### Scenario: A very flat run
- **WHEN** a blue run drops 30 m over 1,000 m, an average of 3%
- **THEN** it takes 1,000 m ÷ 3.3 m/s × 1.4, about 424 s, not 1.5 s × 30 m = 45 s

#### Scenario: A flat way round and a proper run
- **WHEN** two runs of 1,000 m lead to the same lift, one averaging 3% and one 20%
- **THEN** the flat one feels about 424 s and the 20% one about 303 s, so routes and lap choices favour the 20% run

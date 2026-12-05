# Spec Delta

## MODIFIED Requirements

### Requirement: Skiers live in villages in proportion to their own lifts
The domain's skiers SHALL be its total lift capacity ÷ 5.4 (`CAPACITY_PER_SKIER`), a ratio tuned so that modelled queues match tracked ones (decision 018). They SHALL be shared among villages in proportion to the lift capacity leaving each village, not the terrain above it.

#### Scenario: A small village under big terrain
- **WHEN** a village has one small lift leading up into a large area
- **THEN** its residents are sized by that lift, not by the area above

#### Scenario: Sizing a domain
- **WHEN** a domain's lifts carry 54,000 skiers an hour in all
- **THEN** it has 10,000 skiers

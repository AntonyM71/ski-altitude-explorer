# Spec Delta

## MODIFIED Requirements

### Requirement: Trips start and end where people are
Outbound trips SHALL start from each of the village's stations in proportion to the lifts leaving it, during the morning (busyness-day-simulation), and SHALL end at the first of the destination sector's lift bottoms the route reaches, from where the commuter laps. The trip home SHALL start when the skier heads home (busyness-day-simulation, "Skiers head home in time"), from wherever they are, and SHALL end at the nearest of their village's stations.

#### Scenario: A village with two stations
- **WHEN** a village has two stations, one with twice the lift capacity of the other
- **THEN** two-thirds of its commuters set off from the bigger one

#### Scenario: Going home from where they are
- **WHEN** a commuter lapping in their destination sector heads home
- **THEN** their trip home starts from the junction they're at

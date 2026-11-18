# Spec Delta

## MODIFIED Requirements

### Requirement: Evening rush view
The model SHALL produce an evening rush per hour: each link's traffic averaged over 15:00–17:00 of the simulated day (`HOME_H`, `EVENING_VIEW_TO_H`), as skiers head home in time for their home-by times (busyness-day-simulation).

#### Scenario: A run busy only at the end of the day
- **WHEN** a run is the way home for a village but rarely lapped
- **THEN** it ranks low in the day view and high in the evening view

# mapped-snowmaking Specification

## Purpose

Show which pistes have snowmaking, judged from the snow guns mapped in OpenStreetMap, and say plainly that a run without mapped guns is unknown rather than natural snow only. Rationale and evidence: decision 021.

## Requirements

### Requirement: Snow gun points fetched quarterly
A scheduled job SHALL fetch every OpenStreetMap feature tagged `man_made=snow_cannon` worldwide, as points (a way or relation by its centre), and SHALL run quarterly with the snow aspect re-fit. It SHALL retry a busy or failing server with backoff. It SHALL refuse a result with fewer than `MIN_CANNONS` (5,000) points and fail, leaving the last published file in place.

#### Scenario: A busy server
- **WHEN** the first requests are refused because the server is at capacity
- **THEN** the job waits, retries, and succeeds once a request is served

#### Scenario: An implausibly small result
- **WHEN** a fetch returns fewer than `MIN_CANNONS` points
- **THEN** the job fails and nothing is published

### Requirement: Published points used by the build
The job SHALL publish the points as a release file (`snow-cannons-latest`) and trigger a site deploy. The deploy SHALL build with the published file. With none published, the site SHALL build and deploy without snowmaking information and SHALL show no snowmaking wording at all.

#### Scenario: Nothing published yet
- **WHEN** the deploy finds no published points
- **THEN** the build succeeds, and no run or domain shows snowmaking information

### Requirement: Guns snapped to runs
The build SHALL assign a gun to every downhill run with a line passing within `GUN_SNAP_M` (40 m), at the point on that run nearest the gun. A gun near several runs SHALL count for each of them. Piste areas (polygons) SHALL NOT be assessed.

#### Scenario: A gun beside a piste
- **WHEN** a gun stands 30 m from a run's line
- **THEN** it counts for that run, at the point of the run nearest to it

#### Scenario: A gun between two runs
- **WHEN** a gun is within `GUN_SNAP_M` of two runs
- **THEN** it counts for both

#### Scenario: A gun too far away
- **WHEN** a gun is more than `GUN_SNAP_M` from every run
- **THEN** it counts for no run

### Requirement: Coverage along the run
A run's coverage SHALL be the share of its length lying within `REACH_M` (75 m) of one of its guns, measured along the run, with overlapping stretches counted once and stretches clipped to the run's ends.

#### Scenario: Evenly spaced guns
- **WHEN** a run's guns are at most twice `REACH_M` apart, and its first and last guns are within `REACH_M` of its ends
- **THEN** its coverage is 100%

#### Scenario: One gun on a long run
- **WHEN** a 1 km run has a single gun in its middle
- **THEN** its coverage is 15%

### Requirement: The mapped snowmaking flag
A run SHALL have **mapped snowmaking** when its coverage is at least `COVERED` (50%). Every other run, with or without guns, SHALL be described as having no snowmaking mapped, and SHALL NOT be described as having no snowmaking.

#### Scenario: A mostly covered run
- **WHEN** a run's coverage is 60%
- **THEN** it has mapped snowmaking

#### Scenario: A run with a few guns
- **WHEN** a long run has guns along only a short stretch, giving 20% coverage
- **THEN** it does not have mapped snowmaking, and the site says no snowmaking is mapped on it

### Requirement: What a run shows
When snowmaking information is available, a run's popup SHALL say whether it has mapped snowmaking. If it has any guns, the popup SHALL also give the number of guns and the coverage.

#### Scenario: A run with guns
- **WHEN** a visitor opens a run with mapped snowmaking
- **THEN** the popup says "Mapped snowmaking", with its number of guns and its coverage

#### Scenario: A run without guns
- **WHEN** a visitor opens a run with no guns snapped to it
- **THEN** the popup says no snowmaking is mapped

### Requirement: What a domain shows
When snowmaking information is available, a domain's statistics SHALL show the km of runs with mapped snowmaking, the share of the domain's run km this is, and the number of distinct guns snapped to its runs. A gun SHALL count once per domain even when it counts for several runs.

#### Scenario: A domain with mapped guns
- **WHEN** a visitor opens a domain with guns snapped to its runs
- **THEN** its statistics show mapped-snowmaking km, its share, and the gun count

#### Scenario: A domain with none
- **WHEN** a domain has no guns snapped to its runs
- **THEN** its statistics say no snowmaking is mapped, without implying the domain has none

### Requirement: A snowmaking outline on the map
When snowmaking information is available, the site SHALL offer a "Snowmaking" checkbox beside "Adjust for aspect", ticked by default. With it ticked, the piste map SHALL outline every run with mapped snowmaking, without changing the run's own colour. Shared links SHALL carry the setting only when it is off (`sm=0`). Without snowmaking information, the checkbox SHALL be hidden.

#### Scenario: Default view
- **WHEN** a visitor opens a domain with snowmaking information and no `snow` parameter
- **THEN** the checkbox is ticked, and runs with mapped snowmaking are outlined

#### Scenario: Only flagged runs
- **WHEN** a domain has runs with and without mapped snowmaking
- **THEN** only the runs with mapped snowmaking are outlined, and each run keeps its grade or busyness colour

#### Scenario: Below the snow line
- **WHEN** an outlined run lies below the snow line
- **THEN** its outline fades the way the run does

#### Scenario: Turning it off
- **WHEN** a visitor unticks the checkbox
- **THEN** the outlines disappear, and a shared link carries `sm=0`, which reopens with it unticked

#### Scenario: No data
- **WHEN** the site was built without snowmaking information
- **THEN** the checkbox is hidden and no outline is drawn

### Requirement: Explained and credited
The About box SHALL explain that snowmaking comes from snow guns mapped in OpenStreetMap, that mapping is incomplete in some resorts, so a run without mapped snowmaking may still have it, and that the snow line does not account for it. It SHALL credit OpenStreetMap contributors.

#### Scenario: Reading the About box
- **WHEN** a visitor opens the About box
- **THEN** it explains mapped snowmaking and its limits, and credits OpenStreetMap

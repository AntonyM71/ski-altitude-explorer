# Spec Delta

## Purpose

Let a visitor count runs with mapped snowmaking as kept open below the natural snow line, by a shift S per domain estimated from how cold the domain's winters are. Rationale and evidence: decision 022.

## ADDED Requirements

### Requirement: S from cold hours
A domain's S SHALL be `intercept` + `slope` × cold hours, with the constants from the committed fit file (`snowmaking_shift.json`). Cold hours SHALL be held to the fit's range (`hours_min`–`hours_max`) first, so S is never extrapolated. Cold hours are the mean hours per snowmaking season with a wet-bulb temperature below `threshold_c` (−2 °C). The season runs November–February in the northern hemisphere and May–August in the southern.

#### Scenario: Inside the fitted range
- **WHEN** a domain has cold hours within the fit's range
- **THEN** its S is the fitted line at those hours

#### Scenario: Warmer than any fitted massif
- **WHEN** a domain has fewer cold hours than `hours_min`
- **THEN** its S is the line at `hours_min`

#### Scenario: A southern-hemisphere domain
- **WHEN** a domain lies south of the equator
- **THEN** its cold hours are counted over May–August

### Requirement: Cold hours per gunned domain, fetched daily
A scheduled daily job SHALL take the domains with any run that has mapped snowmaking from the deployed site's statistics. For each, it SHALL count cold hours at the domain's median piste altitude over the `WINTERS` (10) most recent complete seasons. A season is complete when at least `COMPLETE` (95%) of its hours have data.

#### Scenario: A domain with mapped snowmaking
- **WHEN** a domain has at least one run with mapped snowmaking
- **THEN** the job counts its cold hours

#### Scenario: A domain without
- **WHEN** a domain has no run with mapped snowmaking
- **THEN** the job makes no request for it

### Requirement: Only new or stale domains fetched
The job SHALL keep each domain's last published hours, and SHALL fetch a domain again only when it has none, when its seasons end more than `STALE_YEARS` (3) years before the latest complete season, or when its median altitude has moved more than `ALT_TOL_M` (100 m) from the altitude its hours were counted at.

#### Scenario: Nothing changed
- **WHEN** a domain's hours are recent and its median altitude is unchanged
- **THEN** the job reuses them without a request

#### Scenario: The piste map changed
- **WHEN** a domain's median altitude has moved 150 m since its hours were counted
- **THEN** the job fetches its hours again

### Requirement: Within the weather service's free quota
A run SHALL fetch at most `MAX_FETCH` (15) domains. At the first refusal for the service's rate limit it SHALL stop without retrying. Either way it SHALL keep every domain fetched so far, publish them, and succeed, and domains it did not reach SHALL be fetched on a later run. A domain whose data has no complete season SHALL get no hours.

#### Scenario: More domains than one run fetches
- **WHEN** 40 domains need fetching
- **THEN** the run fetches 15, publishes them, and later runs fetch the rest

#### Scenario: The rate limit is reached
- **WHEN** the service refuses a request part-way through the run
- **THEN** no further request is made, the hours fetched so far are published, and the next run carries on

#### Scenario: Nothing to fetch
- **WHEN** every gunned domain's hours are fresh
- **THEN** the run makes no request to the weather service and publishes nothing

#### Scenario: Missing data
- **WHEN** a domain's data has no complete season
- **THEN** it gets no hours and so no S

### Requirement: Published hours used by the build
The job SHALL publish the hours as a release file (`snow-coldhours-latest`), with each domain's hours, the seasons counted and the altitude, and SHALL trigger a site deploy when the file changed. The deploy SHALL build with the published file. With none published, the site SHALL build and deploy without S, and the Snowmaking checkbox SHALL only outline.

#### Scenario: Nothing published yet
- **WHEN** the deploy finds no published cold hours
- **THEN** the build succeeds, no domain has S, and ticking "Snowmaking" outlines runs without shifting them

#### Scenario: A domain newly gunned
- **WHEN** a domain gains mapped snowmaking after the last cold-hours run
- **THEN** it has no S until a later run fetches its hours

### Requirement: The page makes no weather requests
The page SHALL read each domain's S from the build's output and SHALL make no request to the weather service.

#### Scenario: Ticking the checkbox
- **WHEN** a visitor ticks "Snowmaking"
- **THEN** no request goes to the weather service

### Requirement: The Snowmaking checkbox also counts S
The site's single "Snowmaking" checkbox (see mapped-snowmaking) SHALL, when ticked, both outline flagged runs and count them with S. There SHALL be no separate checkbox for S.

#### Scenario: Ticking it
- **WHEN** a visitor ticks "Snowmaking"
- **THEN** flagged runs are outlined and, in domains with S, counted S higher

#### Scenario: Unticking it
- **WHEN** a visitor unticks "Snowmaking"
- **THEN** no run is outlined or shifted

### Requirement: What counting snowmaking changes
With the checkbox ticked, every run with mapped snowmaking in a domain with S SHALL count as if the snow line were S lower for it, everywhere the site uses the snow line: the domain statistics and their ranking (including the grade filters), the piste map's fading, the run profile and the altitude histogram. Runs without mapped snowmaking, and piste areas, SHALL NOT move.

#### Scenario: A gunned run below the line
- **WHEN** a flagged run lies 300 m below the snow line in a domain with S of 600 m
- **THEN** it is drawn as above the snow line, its profile agrees, and its km count above the snow line in the domain's statistics

#### Scenario: The map and the statistics agree
- **WHEN** the checkbox is ticked and the snow line is moved
- **THEN** a run is faded on the map exactly when the statistics count it below the snow line

#### Scenario: The ranking moves
- **WHEN** a visitor ticks the checkbox with the snow line below some domains' gunned runs
- **THEN** those domains' ranked figures rise by their flagged km now counted above the line, and the ranking reorders

#### Scenario: A run without guns
- **WHEN** a run has no mapped snowmaking
- **THEN** ticking the checkbox does not change it

#### Scenario: A domain without S
- **WHEN** a domain has flagged runs but no S yet
- **THEN** its runs are outlined but not shifted, and its histogram says snowmaking is not counted for this domain yet

### Requirement: Histogram titled
With the checkbox ticked, the altitude histogram SHALL be titled to say it counts snowmaking.

#### Scenario: Ticked
- **WHEN** a visitor ticks the checkbox and opens a domain with S
- **THEN** the histogram title says it counts snowmaking

### Requirement: Shifts add with aspect
With "Adjust for aspect" also ticked, a flagged run's aspect shift and S SHALL both apply, and the histogram SHALL be by equivalent altitude with the flagged runs counted S higher.

#### Scenario: Both ticked
- **WHEN** "Snowmaking" and "Adjust for aspect" are both ticked and a flagged run faces the equator
- **THEN** it counts at its equivalent altitude, raised by S

### Requirement: Words and credits
Where the site describes a shifted run, it SHALL say it is "kept open by snowmaking in most winters, if the guns run", and SHALL NOT say it is open now. The About box SHALL explain that S is the most snowmaking can do with enough capacity, that runs with no guns mapped gain nothing, and it SHALL credit Spandre et al. 2019, Open-Meteo.com (CC BY 4.0) and Copernicus ERA5-Land.

#### Scenario: A shifted run's popup
- **WHEN** a visitor opens a flagged run with the checkbox ticked
- **THEN** the popup says it is kept open by snowmaking in most winters, if the guns run, and gives S

#### Scenario: Reading the About box
- **WHEN** the site has S for any domain
- **THEN** the About box explains S and its limits, and credits the three sources

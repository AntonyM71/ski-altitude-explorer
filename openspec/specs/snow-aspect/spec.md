# snow-aspect Specification

## Purpose
Let the site's snow line account for which way a piste faces, by counting each piste at the altitude where a pole-facing slope would hold the same snow. The strength of the effect is fitted from Météo-France's open snow model and kept current by a scheduled re-fit. Rationale and evidence: decision 020.

## Requirements

### Requirement: An aspect adjustment, on by default
The site SHALL offer an "Adjust for aspect" checkbox, ticked by default. With it ticked, the snow line SHALL be the snow line on pole-facing slopes (north-facing in the northern hemisphere, south-facing in the southern), and every piste SHALL count at its equivalent altitude on such a slope. With it unticked, the site SHALL count pistes at their own altitudes. The setting SHALL be kept in a shared link only when it is off (`aspect=0`), so links without the parameter keep working and mean on.

#### Scenario: Default view
- **WHEN** a visitor opens the site with no `aspect` parameter
- **THEN** the checkbox is ticked and the adjustment is applied

#### Scenario: Turning it off
- **WHEN** a visitor unticks the checkbox
- **THEN** pistes count at their own altitudes, and a shared link carries `aspect=0`

### Requirement: What the adjustment changes
With the adjustment on, it SHALL apply to the same snow line everywhere the site uses one: the domain statistics and their ranking (including the grade filters, so the left column and "By grade" agree with the total), the piste map's fading of runs below the snow line, the run profile, and the altitude histogram. The histogram SHALL be titled to say it is by equivalent altitude, and SHALL show the median equivalent altitude.

#### Scenario: Grade filters with the adjustment on
- **WHEN** the adjustment is on and a visitor filters by grade
- **THEN** the left column's totals and the per-grade breakdown use the same adjusted bands as the total view

#### Scenario: The map and the statistics agree
- **WHEN** the adjustment is on and the snow line is moved
- **THEN** a run is faded on the map exactly when the statistics count it below the snow line

### Requirement: A piste's shift
A piste's shift SHALL be A × f, where f = (1 − cos aspect) ÷ 2 runs from 0 for a pole-facing piste to 1 for an equator-facing one, and A is the domain's strength of the aspect effect in metres. A piste SHALL count at its altitude minus its shift. Aspect SHALL be measured from north in the northern hemisphere and from south in the southern, so the hemisphere sets which faces are shady and not how strong the effect is.

#### Scenario: Equator-facing and pole-facing
- **WHEN** one piste faces the equator and another faces the pole at the same altitude
- **THEN** the equator-facing one counts A metres lower, and the pole-facing one is unmoved

#### Scenario: Across the equator
- **WHEN** the same run geometry is built north and south of the equator
- **THEN** a run facing the equator gets f near 1 in both, and one facing the pole gets f near 0

### Requirement: Aspect from the run's descent
A run's f SHALL come from the bearing of the vector sum of its descending segments, so bends and switchbacks add no noise. A piste area's f SHALL come from the bearing from its highest outline vertex to its lowest. A run with no descending segments, or no usable elevations, SHALL get f = 0.5 and SHALL NOT produce a missing value in any altitude band.

#### Scenario: A switchbacking run
- **WHEN** a run zigzags down a slope
- **THEN** its aspect follows the slope's overall direction, not its individual segments

#### Scenario: A flat run
- **WHEN** a run is flat, or all its elevations are missing
- **THEN** its f is 0.5 and the domain's bands contain no missing values

### Requirement: Strength from the domain's altitude
A domain's A SHALL be `intercept + slope × altitude`, where the altitude is the domain's median piste altitude held to the altitude range the fit covers (`alt_min` to `alt_max`). A SHALL NOT extrapolate outside that range. A SHALL NOT depend on latitude. A domain's A SHALL be the one used for that domain wherever it is shown, so a sub-area and the linked domain containing it MAY shift the same run differently.

#### Scenario: A domain outside the fitted range
- **WHEN** a domain's median altitude is below `alt_min` or above `alt_max`
- **THEN** its A is the value at the nearest end of the range

#### Scenario: A sub-area and its parent
- **WHEN** a sub-area and the domain that contains it have different median altitudes
- **THEN** each page shifts runs by its own domain's A

### Requirement: Altitude bands shifted without storing segments
The build SHALL produce each domain's piste length by equivalent altitude by moving each run's length in each band (`BIN`) down by its shift, splitting it between the two bands it then straddles in proportion. The build SHALL write A per domain and f per run, so the page can move each run's snow line without recomputing. The equivalent-altitude bands SHALL be written alongside the plain ones, so the checkbox switches between them without a rebuild.

#### Scenario: A shift that is not a whole number of bands
- **WHEN** a run's shift is not a multiple of the band height
- **THEN** its length in the band is split between the two bands it straddles, and the total length is unchanged

### Requirement: Constants fitted from Météo-France's snow model
A, as a line against altitude, SHALL be fitted from Météo-France's open snow model (Licence Ouverte 2.0, credited "Météo-France") by `snow_aspect.py` and written to `snow_aspect.json`. For each massif the fit SHALL find the snow line (the lowest altitude above which every band has at least `THR_CM` of snow) on slopes of `SLOPE` degrees for each aspect, take each aspect's median shift against the pole-facing line, and fit A as the strength of a cosine of aspect. A massif SHALL count only with at least `MIN_DAYS` paired days for each aspect. The line of A against the middle of each massif's altitude span (mean of its lowest and highest points) SHALL be fitted by least squares, over the massifs the data covers, leaving out any without a lowest point.

#### Scenario: A cosine of aspect
- **WHEN** the shifts for a set of aspects follow a cosine of aspect with amplitude 400 m
- **THEN** the fitted A is 400 m

#### Scenario: A snow line that is never reached
- **WHEN** the top band of a massif's profile has less than `THR_CM` of snow
- **THEN** that profile has no snow line and contributes no shift

### Requirement: What the constants file records
`snow_aspect.json` SHALL record the intercept, slope, correlation, altitude range, fit date, winters used, parameters, per-massif values and source.

#### Scenario: Reading the file
- **WHEN** the build or the page loads `snow_aspect.json`
- **THEN** it finds the intercept, slope and altitude range it needs to compute A, and the source to credit

### Requirement: A scheduled re-fit over complete winters
The constants SHALL be re-fitted on a schedule (quarterly) over the five most recent complete winters, where a winter runs from December of the year before to April and is complete once 1 May has passed. A re-fit SHALL refuse to write, and SHALL fail, when it has fewer than 3 winters with data or fewer than 20 fitted massifs, leaving the existing file unchanged. It SHALL also refuse a fitted line that gives A outside `A_BOUNDS` anywhere in its altitude range.

#### Scenario: Too few winters
- **WHEN** the downloaded data holds fewer than 3 winters with rows
- **THEN** the run reports why, exits unsuccessfully and does not change the output file

#### Scenario: An implausible fit
- **WHEN** the fitted line gives A below or above `A_BOUNDS` somewhere in its range
- **THEN** the run fails and publishes nothing

### Requirement: Published constants used by the build
When the fitted line differs from the published one, the re-fit workflow SHALL publish `snow_aspect.json` as a release file (`snow-aspect-latest`), with the previous and new values and the fit log, and trigger a site deploy. When nothing has been published yet, it SHALL publish its fit. The deploy SHALL build with the published file when there is one, and with the committed `snow_aspect.json` otherwise. No code change or pull request SHALL be needed for new constants.

#### Scenario: The line is unchanged
- **WHEN** a re-fit produces the same intercept, slope and altitude range as the published file
- **THEN** nothing is published and no deploy is triggered

#### Scenario: Nothing published yet
- **WHEN** no release file exists
- **THEN** the first re-fit publishes its result even if it matches the committed file

### Requirement: Explained and credited
The page SHALL explain the adjustment in plain terms in its About box, including the range of A the current fit gives (taken from the loaded constants, so a re-fit cannot leave it stale), and that glaciers and snowmaking are not accounted for. It SHALL credit the data to Météo-France.

#### Scenario: The About box after a re-fit
- **WHEN** the site is deployed with new constants
- **THEN** the About box's stated range of A matches them

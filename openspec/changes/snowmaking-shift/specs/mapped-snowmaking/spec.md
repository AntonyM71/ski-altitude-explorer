# Spec Delta

## MODIFIED Requirements

### Requirement: A snowmaking outline on the map
When snowmaking information is available, the site SHALL offer a "Snowmaking" checkbox beside "Adjust for aspect", unticked by default. With it ticked, the piste map SHALL outline every run with mapped snowmaking, without changing the run's own colour, and the snow line SHALL count S for those runs (see snowmaking-shift). Shared links SHALL carry the setting only when it is on (`sm=1`). Without snowmaking information, the checkbox SHALL be hidden.

#### Scenario: Default view
- **WHEN** a visitor opens a domain with snowmaking information and no `sm` parameter
- **THEN** the checkbox is unticked, and no run is outlined or shifted

#### Scenario: Only flagged runs
- **WHEN** the checkbox is ticked and a domain has runs with and without mapped snowmaking
- **THEN** only the runs with mapped snowmaking are outlined, and each run keeps its grade or busyness colour

#### Scenario: Below the snow line
- **WHEN** an outlined run lies below the snow line even after its shift
- **THEN** its outline fades the way the run does

#### Scenario: Turning it on
- **WHEN** a visitor ticks the checkbox
- **THEN** the outlines appear, and a shared link carries `sm=1`, which reopens with it ticked

#### Scenario: Turning it off
- **WHEN** a visitor unticks the checkbox
- **THEN** the outlines and the shift disappear, and a shared link carries no `sm` parameter

#### Scenario: An older link
- **WHEN** a visitor opens a link carrying `sm=0`
- **THEN** the checkbox is unticked

#### Scenario: No data
- **WHEN** the site was built without snowmaking information
- **THEN** the checkbox is hidden and no outline is drawn

### Requirement: Explained and credited
The About box SHALL explain that snowmaking comes from snow guns mapped in OpenStreetMap, that mapping is incomplete in some resorts, so a run without mapped snowmaking may still have it, and that the snow line accounts for it only when the "Snowmaking" checkbox is ticked and the domain has S. It SHALL credit OpenStreetMap contributors.

#### Scenario: Reading the About box
- **WHEN** a visitor opens the About box
- **THEN** it explains mapped snowmaking and its limits, and credits OpenStreetMap

#### Scenario: Without S
- **WHEN** the site was built without cold hours
- **THEN** the About box says the snow line does not account for snowmaking

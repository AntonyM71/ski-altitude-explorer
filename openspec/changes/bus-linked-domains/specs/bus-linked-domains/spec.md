# Spec Delta

## Purpose

Let readers who don't mind a short ski bus see a valley's linked domains as one bus-linked domain, without changing what the site counts as a linked domain. Rationale and the listed domains: decision 023.

## ADDED Requirements

### Requirement: Bus-linked domains are listed by hand
The build SHALL take bus-linked domains from a hand-kept list (`BUS_LINKS`), each a name and the names of the ski areas it joins. Each listed ski area SHALL stand for the linked domain that contains it, so listing any member of a joined domain brings in the whole joined domain. The build SHALL NOT infer bus links from distance or any other data.

#### Scenario: A listed member of a joined domain
- **WHEN** a bus-linked domain lists a ski area that the build joined with others into one linked domain
- **THEN** that whole linked domain is a member of the bus-linked domain

#### Scenario: Two nearby domains not listed
- **WHEN** two linked domains lie a short bus ride apart but no bus-linked domain lists them
- **THEN** they stay separate in every view

### Requirement: A listing that doesn't resolve
The build SHALL report every listed ski-area name it can't find and leave that member out. A bus-linked domain with fewer than two distinct members after that SHALL NOT be made. The build SHALL fail when a listed name matches more than one ski area, when a linked domain is a member of two bus-linked domains, or when a listed ski area is a pass network.

#### Scenario: A misspelt name
- **WHEN** a listed ski-area name matches no ski area
- **THEN** the build reports it, and the bus-linked domain is made from its other members if at least two remain

#### Scenario: One member left
- **WHEN** only one of a bus-linked domain's listed names resolves, or all resolve to the same linked domain
- **THEN** no bus-linked domain is made

#### Scenario: A name shared by two ski areas
- **WHEN** a listed name matches two ski areas
- **THEN** the build fails and publishes nothing, so the list can be made unambiguous

#### Scenario: A domain in two lists
- **WHEN** two bus-linked domains both list ski areas of the same linked domain
- **THEN** the build fails and publishes nothing

### Requirement: Counted as one domain
A bus-linked domain SHALL be a domain holding every run and lift of its members once. Its statistics (piste km by altitude and by grade, equivalent altitudes, median altitude, top lift, mapped snowmaking) SHALL be computed from those runs and lifts the same way as for any other domain. Its id SHALL come from its listed name, so a shared link to it survives members being added or removed.

#### Scenario: A run tagged to two members
- **WHEN** a run belongs to two of a bus-linked domain's members
- **THEN** it counts once in the bus-linked domain's piste km

#### Scenario: A member added to the list
- **WHEN** a ski area is added to a bus-linked domain's list and the site is rebuilt
- **THEN** the bus-linked domain keeps its id, and a shared link to it still opens it

### Requirement: Members stay linked domains
A bus-linked domain's members SHALL remain linked domains, with their own statistics unchanged. Being a member SHALL NOT make a domain a sub-area: it SHALL still be shown wherever linked domains are shown, unless bus links are counted.

#### Scenario: Bus links not counted
- **WHEN** "Linked domains" is ticked and "Count bus links" is not
- **THEN** each member is listed and ranked as a linked domain, and the bus-linked domain is not shown

### Requirement: A "Count bus links" checkbox
The site SHALL offer a "Count bus links" checkbox beside "Linked domains", unticked by default. A shared link SHALL carry it only when it is ticked (`bus=1`), so links without the parameter keep working and mean unticked. The checkbox SHALL be disabled while "Linked domains" is unticked.

#### Scenario: Default view
- **WHEN** a visitor opens the site with no `bus` parameter
- **THEN** the checkbox is unticked

#### Scenario: Ticking it
- **WHEN** a visitor ticks the checkbox
- **THEN** a shared link carries `bus=1`, and opening that link shows the checkbox ticked

### Requirement: Which domains are shown
With "Linked domains" and "Count bus links" both ticked, the site SHALL show each bus-linked domain and hide its members, in the plot, the index and the map's domain markers. With only "Linked domains" ticked, it SHALL hide bus-linked domains. With "Linked domains" unticked, it SHALL show every domain, bus-linked domains included.

#### Scenario: Counting bus links
- **WHEN** both checkboxes are ticked
- **THEN** a bus-linked domain is ranked by its own km above the snow line, and none of its members appears beside it

#### Scenario: Every domain
- **WHEN** "Linked domains" is unticked
- **THEN** bus-linked domains, their members, sub-areas and pass networks are all listed

### Requirement: Search reaches hidden domains
Search SHALL find bus-linked domains and their members whatever the checkboxes say. Picking one that the current view hides SHALL show it on the right without changing the checkboxes, as for a sub-area.

#### Scenario: Picking a hidden bus-linked domain
- **WHEN** "Count bus links" is unticked and a visitor searches for and picks a bus-linked domain
- **THEN** it is shown as the selected domain, and the checkboxes are unchanged

### Requirement: Naming the bus links
A bus-linked domain's title card SHALL name its members, up to five, as linked by ski bus. A member's title card and search entry SHALL name the bus-linked domain it belongs to, worded so it is not mistaken for a sub-area.

#### Scenario: A member's title card
- **WHEN** a visitor selects a member of a bus-linked domain
- **THEN** its title card says it is linked by ski bus to that bus-linked domain, not that it is part of it

### Requirement: Explained
The About box SHALL explain that a bus-linked domain joins linked domains a short ski bus apart on the same lift pass, that the list is kept by hand, and that some domains OpenSkiMap groups already include a bus link.

#### Scenario: Reading the About box
- **WHEN** a visitor opens the About box
- **THEN** it explains bus-linked domains and the "Count bus links" checkbox

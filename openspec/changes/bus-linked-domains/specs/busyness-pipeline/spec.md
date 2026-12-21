# Spec Delta

## MODIFIED Requirements

### Requirement: Domains are those the site shows
The pipeline SHALL prepare busyness for domains by the site's domain id, including linked domains, using the same membership of ski areas, runs and lifts as the site's statistics. It SHALL NOT look domains up by name. It SHALL NOT prepare busyness for bus-linked domains, since skiers can't move between their members on the network; their members SHALL be prepared as linked domains.

#### Scenario: A linked domain
- **WHEN** the site joins several ski areas into one linked domain
- **THEN** its busyness structure covers the runs and lifts of all its members, under the linked domain's id

#### Scenario: Two ski areas with the same name
- **WHEN** two unrelated ski areas share a name
- **THEN** each domain's structure contains only its own runs and lifts

#### Scenario: A bus-linked domain
- **WHEN** the site makes a bus-linked domain from two linked domains
- **THEN** no busyness structure is prepared for the bus-linked domain, and each member has its own structure as before

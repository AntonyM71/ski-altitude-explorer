# Ski Altitude Explorer

Ski domains measured by how much of their piste sits above a snow line the reader chooses.

## Domains

**Domain**:
The unit the site ranks and a reader selects: a ski area from OpenSkiMap, or a set of touching ski areas the build joins into one.
_Avoid_: Resort (for the counted unit)

**Ski area**:
A ski area record in OpenSkiMap, the source data a domain is built from.

**Linked domain**:
A domain whose pistes a skier can travel between on skis and lifts, in both directions, with at most a short walk and no vehicle. A separate pass for part of it doesn't stop it being one, and neither does riding a lift down. A run that ends at a bus back doesn't link the place it ends.
_Avoid_: Ski circuit, ski region

**Joined domain**:
A linked domain the build makes from touching ski areas that OpenSkiMap lists separately.

**Sub-area**:
A domain that lies inside another: most of its runs belong to the other domain, or it is a member of a joined domain.

**Bus-linked domain**:
Linked domains joined by a frequent ski bus included in the lift pass: a short ride within one valley or town.
_Avoid_: Linked domain (for the whole), pass network

**Pass network**:
A domain sharing one lift pass across separate valleys, reached by a drive or a long bus. It is never the parent of a sub-area, and is neither a linked nor a bus-linked domain.
_Avoid_: Ski region, linked domain

**Region**:
A rough mountain area used to filter domains, such as the Alps or the Pyrenees, assigned from a domain's country and position. It is not a geological or political unit.

**Resort**:
The real-world operator or place, used only in prose about how resorts behave (how they measure or advertise piste km), never for what the site counts.

## Pistes

**Piste**:
Any downhill terrain the site counts: a run or a piste area. Ski routes, freeride and backcountry lines are not pistes.
_Avoid_: Slope, trail

**Run**:
A piste mapped as a line down the slope.

**Piste area**:
A piste mapped only as an outline, with no run along it, whose length is estimated from its shape.

**Piste km**:
The horizontal length of a domain's pistes, runs and piste areas together, as mapped.
_Avoid_: Slope km, advertised km

**Grade**:
The site's colour class for a piste: green, blue, red, black or ungraded, in European convention. Grades aren't comparable with North American or Japanese colours.
_Avoid_: Difficulty (OpenSkiMap's source value, from which the grade is mapped)

## Altitude and snow

**Snow line**:
The single altitude the reader chooses, above which pistes count as having snow. With the aspect adjustment on, it is the snow line on pole-facing slopes.

**Median altitude**:
The altitude with half a domain's piste km above it and half below.

**Top lift**:
The highest point any of a domain's lifts reaches.

**Km above the snow line**:
A domain's piste km at or above the snow line: the measure the site ranks by.
_Avoid_: High piste

**Share above the snow line**:
Km above the snow line as a share of the domain's piste km.

**Shift**:
The metres a piste counts below its own altitude.

**Pole-facing / equator-facing**:
Which way a piste faces relative to the sun: north- and south-facing in the northern hemisphere, the reverse in the southern.
_Avoid_: North-facing, south-facing (except on the page, for the northern hemisphere)

**Aspect strength (A)**:
A domain's figure for how much lower an equator-facing piste counts than a pole-facing one at the same altitude.
_Avoid_: Aspect shift

**Aspect fraction (f)**:
How far a piste faces the equator, from 0 for pole-facing to 1 for equator-facing. Its shift is A × f.

**Equivalent altitude**:
The altitude a piste counts at after a shift, such as the altitude a pole-facing slope would need to hold the same snow.
_Avoid_: Adjusted altitude

**Reliability line**:
A modelled altitude above which a piste holds enough snow in most winters. It comes from a snow model, not from the reader, and is never called the snow line.
_Avoid_: Natural snow line

## Snowmaking

**Snow gun**:
A snowmaking machine mapped in OpenStreetMap, counted for every run whose line passes close to it.
_Avoid_: Snow cannon, snowmaker

**Coverage**:
The share of a run's length within reach of its snow guns.

**Mapped snowmaking**:
A run whose coverage is at least half. A run without it has "no snowmaking mapped", never "no snowmaking".

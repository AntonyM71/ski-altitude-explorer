
## Busyness

**Skiers**:
The people on a domain on a modelled typical day.
_Avoid_: Population

**Beds**:
A domain's published bed count: a reference to check skiers against, never the same thing.

**Village**:
A place where skiers stay, with lift stations leaving it.
_Avoid_: Base, station, resort

**Lift station**:
A lift's top or bottom.
_Avoid_: Station (on its own, since in French it means a resort)

**Network**:
A domain's runs and lifts as directed links that skiers move through.

**Link**:
One piece of the network: a stretch of run (downhill), a lift (uphill), a walk, or a ride down a lift.

**Junction**:
A point where links meet.

**Pull**:
How strongly an option at a junction draws skiers.

**Sector**:
A group of lifts that mostly exchange skiers among themselves, found from the network. For now it serves as both home area and destination.

**Home area**:
The part of a domain where a village's skiers count as local.

**Destination**:
A place within a domain that skiers travel to for the day.
_Avoid_: Ski area (reserved for the OpenSkiMap record)

**Lapping skier**:
A skier skiing laps in their home sector, or in their destination once there.
_Avoid_: Local

**Commuter**:
A skier who spends the day in a sector other than their home one.

**Lap**:
One descent from a lift's top to the next lift.

**Committed lap**:
A lap where the skier picks the next lift at a junction and skis there without choosing again.

**Ability group**:
One of three groups of skiers, each with its own sense of how slow each grade feels.

**Traffic**:
Skiers an hour on a run or lift.

**Busyness**:
Traffic as a relative index within one domain, never a count of people.
_Avoid_: Crowding, usage

**Load**:
A lift's skiers boarded an hour as a share of its capacity.

**Demand**:
A lift's load plus the growth of its queue, as a share of its capacity.

**View**:
One time of day the model reports: the day average, the morning rush or the evening rush.

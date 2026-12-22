# Proposal

## Why

The site ranks only linked domains: places you can ski between on skis and lifts. Many skiers don't mind a short ski bus between linked domains in one valley, where the bus is frequent and the lift pass covers it. For them, a valley whose linked domains add up to a big area is as good as one big linked domain. Today the site gives them no way to see such valleys as one. OpenSkiMap already groups some bus-linked valleys and not others, so similar valleys come out differently (decided in the glossary session of 2026-12-21; see `GLOSSARY.md`, "Bus-linked domain").

## What Changes

- A hand-kept list of **bus-linked domains** in the build. Each is named, and lists the ski areas whose linked domains it joins.
- The build makes each bus-linked domain a domain like a joined domain: every run and lift of its members, counted once. Its members stay linked domains in their own right.
- A **"Count bus links"** checkbox beside "Linked domains", off by default. Ticked, the site shows each bus-linked domain in place of its members. Unticked, it shows the members and hides the bus-linked domain. A shared link carries the setting only when it is on (`bus=1`).
- The title card and search name a bus-linked domain's members, and say of a member which bus-linked domain it belongs to.
- The busyness model is not run on bus-linked domains, since skiers can't move between their members on the network. Their members are modelled as before.
- The About box explains bus-linked domains.
- A decision record (023) lists the first bus-linked domains and the reasoning, including why OpenSkiMap groupings that need a bus are not split.

## Capabilities

### New Capabilities
- `bus-linked-domains`: which domains are bus-linked, how the build counts them, and how the site shows them against linked domains.

### Modified Capabilities
- `busyness-pipeline`: "Domains are those the site shows" gains the rule that bus-linked domains are not modelled.

## Impact

- `build_stats.py`: a new hand-kept list, and bus-linked domains made after the joined domains, reusing the joined domains' code. New fields on members and on bus-linked domains in `stats.json`. `domains.json` (busyness) leaves bus-linked domains out.
- `index.html`: the new checkbox, its link parameter, the domain filter, search pinning, the title card and the About box.
- `docs/decisions/023-bus-linked-domains.md`, its row in the decisions index, and `README.md`'s "Linked domains and pass networks".
- No new dependencies. Domains without a bus link, pass networks and shared links that leave out `bus` are unchanged.

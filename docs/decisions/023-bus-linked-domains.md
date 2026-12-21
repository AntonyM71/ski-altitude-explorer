# 023. Bus-linked domains: a switch to count linked domains a ski bus apart

**Status:** Proposed: accepted once deployed.

**Builds on:** [001](001-join-touching-ski-areas.md) (joining touching ski areas into linked domains) and [002](002-joined-domain-identity.md) (how a joined domain is counted and identified).

## Context

The site ranks **linked domains**: pistes a skier can travel between on skis and lifts, in both directions, with at most a short walk ([GLOSSARY.md](../../GLOSSARY.md)). Many skiers are happy to take a short ski bus between linked domains in one valley, when the bus is frequent and the lift pass covers it. Chamonix's areas and Davos Klosters's mountains are each a valley of linked domains like this, and they rank as separate small domains.

OpenSkiMap is inconsistent here. It groups some bus-linked valleys as one ski area (Les Portes du Soleil, where small parts are reached only by bus; Mayrhofen Hippach, with Penken and Ahorn on either side of the town), and lists others as separate areas (Chamonix, Davos Klosters).

## Decision

1. **A bus-linked domain** joins linked domains a short ski bus apart, within one valley or town, on the same lift pass. Longer journeys between separate valleys make a **pass network** instead (Dolomiti Superski, Ski amadé, and the Zillertal Superskipass with Hintertux).
2. **Listed by hand** in `BUS_LINKS` in `build_stats.py`: a name and the OpenSkiMap names of the ski areas it joins. Each listed ski area brings in the whole linked domain it belongs to. There's no automatic inference: OpenSkiMap has no bus or pass data, and distance alone would join valleys that no bus links.
3. **First sets** (the owner's choice, 2026-12-21):
   - **Chamonix:** Brévent/Flégère (Chamonix), Les Grands Montets, Balme - Vallorcine, Les Houches - Saint-Gervais, and the village areas La Poya, Les Planards, Le Tourchet and Les Chosalets. ("Petit Chamonix" in OpenSkiMap is in Quebec, not Chamonix.)
   - **Davos Klosters:** Parsenn, Jakobshorn, Madrisa, Rinerhorn, Schatzalp/Strela and Bündalift – Davos.
4. **Counted like a joined domain:** every run and lift of its members once. Members stay linked domains in their own right; they don't become sub-areas.
5. **A "Count bus links" checkbox, off by default.** On, each bus-linked domain replaces its members in the ranking. Off, the site ranks linked domains as before.
6. **OpenSkiMap groupings that already include a bus are kept whole** ([ideas-and-fixes](../ideas-and-fixes.md) item 28). Splitting them by connected runs and lifts would need the busyness network in the site's build for a small change: in Les Portes du Soleil only small parts are cut off.
7. **No busyness on bus-linked domains.** Skiers can't move between members on the network, so only the members are modelled.

## What it costs

- **A hand-kept list goes stale** when OpenSkiMap renames an area. The build reports names it can't find, and fails on a name that matches two areas.
- **Inconsistency remains in the default view:** Les Portes du Soleil counts as one linked domain with its bus link, while Chamonix doesn't.
- **Ids:** a bus-linked domain's id comes from its listed name, so renaming the set breaks shared links to it.

## Alternatives considered

- **Infer bus links from distance between linked domains:** joins neighbouring valleys with no bus between them, and gives no name.
- **Make members sub-areas of the bus-linked domain:** would hide them from the default linked view, where they belong.
- **Treat bus-linked valleys as pass networks:** hidden in the linked view, so readers who accept a bus would never see them.

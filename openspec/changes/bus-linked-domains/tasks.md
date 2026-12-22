# Tasks

## 1. Decision record

- [x] 1.1 Write `docs/decisions/023-bus-linked-domains.md` (status Proposed), with its row in the decisions index. It covers the definition from `GLOSSARY.md`, the first sets (Chamonix: Brévent/Flégère, Les Grands Montets, Balme–Vallorcine, Les Houches – Saint-Gervais, La Poya, Les Planards, Le Tourchet, Les Chosalets; Davos Klosters: Parsenn, Jakobshorn, Madrisa, Rinerhorn, Schatzalp/Strela, Bündalift), why Les Portes du Soleil and Mayrhofen Hippach are not split, and why Hintertux is a pass network. Verify that every link in it resolves.
- [x] 1.2 Ask the owner whether Les Houches – Saint-Gervais belongs to the Chamonix set, and record the answer in 023. Verify that 023 states it.

## 2. Build

- [x] 2.1 Add `BUS_LINKS` to `build_stats.py`, and a resolver from listed names to distinct linked domains: unresolved names reported, a name matching several ski areas or a pass network failing, a linked domain in two sets failing. Verify with `tests/test_build_bus_links.py` on small fixtures covering each scenario of "A listing that doesn't resolve".
- [x] 2.2 Make each bus-linked domain from its members' flattened areas with `linked_domain`: id `bus-` + hash of its name, listed name, `bus` member names, and `bus_parent` on each member. Verify in the test that a run tagged to two members counts once, members' own statistics are unchanged, and the id doesn't change when a member is added.
- [x] 2.3 Leave bus-linked domains out of `domains.json`, keeping their members. Verify in the test, and check that `busyness-pipeline`'s "A bus-linked domain" scenario holds.
- [x] 2.4 Run the full build. Verify that it prints the bus-linked domains with their members and km, reports no unresolved names, and that `stats.json` holds both sets.

## 3. Page

- [x] 3.1 Add the "Count bus links" checkbox beside "Linked domains": off by default, disabled while "Linked domains" is unticked, read from and written to shared links as `bus=1` only when on. Verify in the browser that a link with `bus=1` reopens ticked and one without opens unticked.
- [x] 3.2 Extend the domain filter and search pinning as in design.md. Verify in the browser each scenario of "Which domains are shown" and "Search reaches hidden domains", with the Chamonix set.
- [x] 3.3 Add the title-card and search wording ("linking by ski bus …", "linked by ski bus to …"). Verify on a bus-linked domain and on one of its members.
- [x] 3.4 Explain bus-linked domains in the About box, and update `README.md`'s "Linked domains and pass networks". Verify that both name the checkbox and say the list is kept by hand.

## Workflow follow-up

- Archive the change once deployed, and set decision 023 to Accepted.

# Design

## Context

The build (`build_stats.py`) makes domains in two passes. First, every OpenSkiMap ski area becomes a domain, with `parent` set when 80% of its runs lie in another and `pass_network` set for the hand-listed `PASS_NETWORKS`. Then `find_linked_sets` groups touching top-level areas, and `linked_domain(members, …)` makes a joined domain from each group, counting every run and lift of its members (and their sub-areas) once. Each member's `parent` becomes the joined domain's id. The page hides any domain with `parent` or `pass_network` while "Linked domains" is ticked. `domains.json`, the busyness pipeline's list, holds the same domains the linked view shows.

`parent` is fixed in the data, while "Count bus links" switches in the browser. So bus-linked membership can't reuse `parent`.

## Goals / Non-Goals

**Goals:**
- Reuse `linked_domain` for the statistics, so a bus-linked domain is counted exactly like a joined domain.
- Switch views in the browser without a rebuild.

**Non-Goals:**
- Splitting OpenSkiMap groupings that already include a bus link (ideas-and-fixes 28).
- Inferring bus links from distance, timetables or pass data.
- Busyness across a bus link.

## Decisions

**A third pass, after the joined domains.** `BUS_LINKS` (name → list of ski-area names) is resolved once every joined domain exists. Each name is looked up among the ski areas. Zero matches is reported and skipped; more than one fails the build. The match is then lifted to its linked domain: the joined domain whose member it is, or else its top-level area through `parent`. Members are those distinct linked domains.
- *Alternative:* list members by domain id. Ids of joined domains are hashes, unreadable in a hand-kept list, so names it is, with the ambiguity check.

**Statistics from the flattened member areas.** `linked_domain` finds runs by `top_of(parent, area) in member_ids`, where `parent` holds only OpenSkiMap sub-areas, not joined membership. So a joined-domain member is expanded into its own member areas (`linked_members[id]`), and `linked_domain` is called on the flattened list. The returned dict then has its `id` (`"bus-" + sha1(name)[:16]`), `name` (the listed name) and member list replaced.
- *Alternative:* a new aggregation function. It would duplicate about 50 lines of counting, aspect and snowmaking code that must stay identical.

**Separate fields, not `parent`.** A bus-linked domain carries `bus: [member names, largest first]`. Each member carries `bus_parent: <bus-linked id>`. The page filter becomes: with "Linked domains" ticked, hide `parent`, `pass_network`, and `bus_parent` when counting bus links or `bus` when not. With it unticked, hide nothing.
- *Alternative:* set members' `parent` when built and invert on the page. That breaks every existing use of `parent` ("part of", search pinning, the busyness list).

**Busyness skips bus-linked domains.** `domains.json` leaves out any domain with `bus`, and keeps its members, which have no `parent`. The busyness pipeline needs no code change.

**Page wiring follows "Linked domains".** The checkbox joins the existing `input` listeners and the shared-link read and write (`bus=1`). Search pinning extends `pinned = !!(a.parent || a.pass_network)` to also pin a domain the current view hides through `bus` or `bus_parent`. The title card adds "linking by ski bus …" from `bus` (as it does from `linked`), and "linked by ski bus to X" from `bus_parent`.

## Risks / Trade-offs

- [OpenSkiMap renames a ski area, and a member silently drops out] → the build prints every unresolved name. With fewer than two members left, the bus-linked domain disappears, and an old shared link to it falls back to the default view, as for any missing id.
- [Run files grow: each bus-linked domain writes its runs again] → a few domains of tens of km each, negligible next to the 4,900 existing files.
- [A bus-linked domain tops the ranking and readers mistake it for one linked domain] → the checkbox is off by default, and the title card names the bus link.

## Migration Plan

No migration. Shared links without `bus` are unchanged, and no existing domain changes id or statistics. Roll back by reverting. Old links carrying `bus=1` then simply ignore it.

# 021. Mapped snowmaking: which runs have snow guns

**Status:** Proposed: accepted once deployed.

**Code:**
- [snow_cannons.py](../../snow_cannons.py): fetches every `man_made=snow_cannon` feature from OpenStreetMap through the Overpass API, and refuses a fetch of fewer than 5,000 points.
- [.github/workflows/snow-aspect.yml](../../.github/workflows/snow-aspect.yml) ("Quarterly data refresh", `cannons` job): publishes the points as the `snow-cannons-latest` release file, which the deploy downloads.
- [build_stats.py](../../build_stats.py) (`gun_grid`, `snap_guns`, `coverage`, `snow_fields`): guns snapped to runs, coverage per run, and mapped-snowmaking km and gun counts per domain.
- [index.html](../../index.html) (`SM`, `smRun`, the `runs-snowmaking` layer): the "Snowmaking" checkbox, the outline on the map, the run popup and the domain statistics.

## Context

Snowmaking changes a piste as much as its altitude or aspect does. Machine-made snow is firmer and icier, and a gunned run stays open when natural snow is thin. Decision 020's sense check hinted at it: at Serre Chevalier, Grande Gargouille (icy) is mostly gunned and Chauvet (good) mostly isn't. The question was whether open data says which runs have snowmaking.

## Data

**OpenSkiMap's run tag is too sparse.** OpenSkiMap exports a `snowmaking` property on runs. In the October 2026 download it was set to yes on 1,541 of 230,617 runs, across 58 of 5,246 ski areas. None of the resorts in [observations.md](../observations.md) has it.

**OpenStreetMap maps the guns themselves.** About 12,000 features are tagged `man_made=snow_cannon`, almost all nodes (12,049 on 2026-12-05). OpenSkiMap doesn't export them. One Overpass query fetches them all, in about 1.7 MB of JSON, which comes to 256 KB once cut down to coordinates. Each gun usually stands at the piste edge.

**Mapping is uneven.** Some resorts have every gun mapped; others have a fraction, or none. Mapped guns against counts from travel guides (undated, not official):

| Domain | Guns mapped | Guns, per guides |
|---|---|---|
| Val Thorens | 66 | about 395, covering about 100 km |
| Tignes–Val d'Isère | 46 | about 430 in Tignes alone |
| Serre Chevalier | 398 | — |
| Grandvalira | 555 | — |

Only 156 of 4,902 top-level domains have any guns mapped. So "no guns mapped" says nothing about a run, and "mapped snowmaking" says only that guns were found.

## Measurements

These figures are from the build on 2026-12-05.

**Gun spacing along a run** (neighbouring guns snapped to the same run): 29 m at the 10th percentile, 64 m at the median, 94 m at the 75th percentile and 172 m at the 90th.

**Runs with a gun within 40 m:** 3,777, of which 2,125 are at least 50% covered.

**Coverage of runs over 500 m with a gun**, in 10% bands from 0–10% to 90–100%: 234, 389, 252, 166, 134, 123, 122, 123, 134, 238. Most runs have a gun or two near a junction or along one stretch. A second group is gunned from end to end, and the middle is flat. So moving the 50% cut-off by 10 points moves about 120 such runs.

**Domains with the most guns mapped:**

| Domain | Guns | Mapped snowmaking |
|---|---|---|
| Grandvalira | 555 | 57 km of 162 (35%) |
| Silvretta Arena | 508 | 45 km of 154 (29%) |
| Baqueira-Beret | 491 | 52 km of 140 (37%) |
| Alta Badia | 477 | 57 km of 125 (46%) |
| KitzSki | 451 | 45 km of 186 (24%) |
| Serre Chevalier | 398 | 38 km of 148 (25%) |

## Sense check against observations

At Serre Chevalier, the owner remembers the mid-mountain as heavily gunned, and the runs that come out covered are mid-mountain runs:
- **Covered:** Luc Alphand 96%, Pelvoux 92%, Marteau 91%, Bez 86%, Traverse 85%, Casse du Bœuf's upper piece 83%, Grande Gargouille 75%.
- **Not covered:** Chauvet 27% (good in [observations.md](../observations.md)), Briance 17%, Pylônes 33%, Route Fréjus 32% and 13%, Vallons 4%.

Grande Gargouille and Route Fréjus were both icy. One is mostly gunned and the other isn't, so snowmaking doesn't explain icy runs on its own. Decision 020's aspect covers Route Fréjus.

At Grandvalira, the owner remembers lots of snowmaking, and the main runs come out at 80–100%: Solanella, Àliga, Rossinyol, Esparver and L'Avi.

## Against published data (Serre Chevalier)

**Resort totals.** Guides give 490–600 snow guns, most often 598, covering "a third of the area" (154 of 410 ha), "30% of slopes", or 80–100 of 250 brochure km (32–40%). The sources measure differently and are undated.

| Measure | Ours |
|---|---|
| Guns mapped | 398, so about 65–80% of the published count |
| Runs with mapped snowmaking (≥ 50% covered) | 37 km of 145, **26%** |
| Covered metres summed over all runs | 42 km, 29% |
| Runs with any gun within 40 m | 84 km, 58% |

The 50% rule comes out just under the published share. Scaled up by the share of guns mapped, it gives about 33–39%, inside the published range. Counting any run with a gun would claim 58%, about double, so the threshold is doing real work.

**Run by run.** The resort's 2020–21 winter map ([skimap.org](https://skimap.org/skimaps/view/19893), Atelier Pierre Novat) draws a light-blue beaded edge along the runs it equips with snowmaking. The map has no legend; this reading follows the convention of Novat's maps. Read by eye for runs in the Chantemerle and Villeneuve sectors:

| Run | 2020 map | Ours | Agree |
|---|---|---|---|
| Luc Alphand | beaded | 96% | yes |
| Mélèzes | beaded | 100% | yes |
| Marteau | beaded | 91% | yes |
| Forêt | beaded | 99% (main piece) | yes |
| Eftanis | beaded | 65% and 85% | yes |
| Draye | beaded, mostly the upper part | 86% | yes |
| Briance | none | 17% | yes |
| Route Aravet | none | no guns | yes |
| Lièvre Blanc | none | 24% | yes |
| Pylônes | none | 33% | yes |
| 3 Croix | none | 34% | yes |
| Vallons | beaded from top to bottom | 4% (one gun) | no: its guns aren't mapped |
| Casse du Bœuf, lower piece | beaded | 32% | no: probably partly unmapped |

Where the guns are mapped, the rule picks out the same runs as the resort's map, including the runs the map leaves unequipped, which a looser rule would get wrong. Both misses are runs whose guns are missing from OpenStreetMap, not errors in the rule, and they account for much of the shortfall in the totals. The map is from 2020, and snowmaking may have been extended since.

## Decision

1. **Fetch the guns quarterly from OpenStreetMap,** and publish them as a release file the deploy downloads. Without one, the site shows no snowmaking information at all.
2. **Snap a gun to every run within `GUN_SNAP_M` = 40 m.** Guns stand at the edge, and 40 m avoids reaching across to the next piste. A gun near two runs counts for both.
3. **Count each gun as covering `REACH_M` = 75 m either way along the run.** Normally spaced guns then cover their run from end to end, and an isolated gun covers 150 m.
4. **A run has mapped snowmaking at `COVERED` = 50% coverage or more.** A 1 km run with one gun is at 15%, so it isn't covered.
5. **Never say "no snowmaking".** A run without the flag has "no snowmaking mapped". Each domain shows its number of guns mapped, so the reader can judge how complete the mapping is.
6. **Outline flagged runs on the map** with an ice-cyan halo outside the white edge, so a run keeps its grade or busyness colour. A "Snowmaking" checkbox beside "Adjust for aspect" switches it, and it's on by default.

## Open

- **Mapping completeness.** A domain-level judgement, such as hiding the flag where few guns are mapped for the domain's size, would need a reference count of guns per resort, and there isn't an open one.
- **Gunned runs and conditions.** Snowmaking could feed the snow line or the busyness model, but the observations don't yet separate its effect from aspect and altitude.
- **A "partly covered" class.** Coverage is stored per run, so the page could show one without changing the pipeline.

## Alternatives considered

- **OpenSkiMap's `snowmaking` tag:** set on under 1% of runs.
- **Guns per km:** counts guns clustered on one stretch as full coverage.
- **The span from the first gun to the last:** counts one gun at each end as full coverage.
- **Fetching at every deploy:** a weekly call to a rate-limited free service, and a busy server could fail the deploy.
- **Recolouring flagged runs, or a dashed line:** clashes with grade and busyness colours, and dashes are unclear at low zoom.

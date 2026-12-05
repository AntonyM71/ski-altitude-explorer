# 020. Snow by aspect: an equivalent altitude for every run

**Status:** Open. The evidence is in; how the site shows it is still to be chosen.

**Code:**
- [prototypes/snow_aspect.py](../../prototypes/snow_aspect.py): snow lines by aspect from Météo-France's snow model, and the fit below.
- [prototypes/snow_aspect_runs.py](../../prototypes/snow_aspect_runs.py): each run's aspect and equivalent altitude, and how chosen runs rank in their domain.

## Context

The site judges a piste's snow by altitude alone. Its snow line is a single altitude: the piste map fades runs below it, and the stats count km above it. A south face and a north face at 2,300 m count the same, and the README and the About box both say the snow line ignores which way slopes face. They don't ski the same. At Montgenèvre, Pharo (south-south-east) was icy in the mornings and slushy in the afternoons, while La Durance and Vallon were in good form. The question was whether any data could put a number on the difference: if the snow reaches a given altitude on a south face, where does it reach on a north face?

This record is for the piste map and the resort stats. The busyness model may use it later ([ideas-and-fixes.md](../ideas-and-fixes.md)).

## Data

Météo-France publishes its snow model's output as open data: [Données de Modèle de Simulation Nivologique](https://www.data.gouv.fr/datasets/donnees-de-modele-de-simulation-nivologique/) (Licence Ouverte 2.0, credited "Météo-France").
- **Coverage:** every day since 1958, with the current year updated daily.
- **Breakdown:** every Météo-France massif (the French Alps, Pyrenees, Corsica, the lower ranges and Andorra), in 300 m altitude bands, for 8 aspects, on slopes of 0°, 20° and 40°.
- **Fields:** snow depth, water equivalent, and melt runoff over the past day.
- **Scope:** natural snow off-piste, with no grooming or snowmaking.

The figures below cover December to April, from January 2021 to December 2026, on 20° slopes. A snow line is the lowest altitude above which every band has at least 30 cm.

## Measurements

**South faces hold snow like north faces 400–650 m lower.** Median height of each aspect's snow line above the north-facing line, in metres:

| Massif | NE | E | SE | S | SW | W | NW |
|---|---|---|---|---|---|---|---|
| Haute-Maurienne | 77 | 219 | 347 | 392 | 323 | 188 | 57 |
| Haute-Tarentaise | 83 | 228 | 367 | 416 | 345 | 206 | 60 |
| Vanoise | 88 | 248 | 373 | 421 | 347 | 209 | 64 |
| Thabor | 87 | 265 | 435 | 488 | 405 | 220 | 62 |
| Pelvoux | 100 | 286 | 494 | 562 | 461 | 250 | 73 |
| Queyras | 133 | 349 | 561 | 649 | 520 | 295 | 91 |

- **The shift follows a cosine:** shift = A × (1 − cos aspect) ÷ 2, with aspect measured from north. A ranges from 396 m (Haute-Maurienne) to 642 m (Queyras), and no aspect strays more than 40 m from the curve. East and west come out at half of A.
- **A is larger in the sunnier southern Alps:** about 400–430 m in the northern massifs, and 560–640 m in Pelvoux and the Queyras.
- **The month barely matters.** Thabor's south-facing shift stays between 473 and 522 m from December to April.
- **East faces lose snow slightly sooner than west.** In every massif, east sits 10–15% above west, and south-east above south-west.

**South faces melt more.** In March at 2,100 m in the Thabor and Pelvoux massifs, a south-facing slope sheds 2.2–2.8 mm of melt a day; a north-facing one sheds 0.1–0.2 mm. What melts by day refreezes at night: the icy mornings and slushy afternoons the owner sees on sunny runs.

**The rule:** a run's *equivalent altitude* is its mean altitude − A × (1 − cos aspect) ÷ 2, the altitude of a north face with the same snow. A run's aspect is the direction of its summed downhill segments on the map.

## Sense check against observations

The owner recalls these runs as icy or in good condition ([observations.md](../observations.md)). The table ranks each run among its domain's named runs, by plain altitude and by equivalent altitude; 0% is the lowest. Serre Chevalier uses Pelvoux's A (557 m) and Val Thorens the Vanoise's (429 m). Neither massif assignment has been checked against Météo-France's boundaries.

| Run | Observed | Faces | Altitude | Rank by altitude | Rank by equivalent altitude | Melt, Feb–Apr |
|---|---|---|---|---|---|---|
| **Val Thorens** (324 runs) | | | | | | |
| Pluviomètre | icy | SSW (212°) | 2,355–2,782 m | 90% | **71%** | 1.2 mm/day |
| Fond | good | NNW (335°) | 2,384–2,793 m | 90% | **94%** | 0.3 mm/day |
| Génépi | good | NW (309°) | 2,363–2,822 m | 88% | **90%** | 0.4 mm/day |
| **Serre Chevalier** (93 runs) | | | | | | |
| Grande Gargouille | icy, sometimes closed | E (91°) | 1,606–2,353 m | 46% | **31%** | 3.4 mm/day |
| Route Fréjus | icy | NE (47°) | 1,400–2,052 m | 22% | **22%** | 3.4 mm/day |
| Chauvet | good | SE (133°) | 2,274–2,403 m | 88% | **54%** | 2.6 mm/day |

**Val Thorens supports the rule, and aspect is the cause.** The three runs share an altitude, so altitude alone ranks them equal (88–90%). With aspect, Pluviomètre sits 375 m below Fond and Génépi in equivalent altitude, and melts three to four times as much.

**Serre Chevalier is consistent with the rule but doesn't test it.** The icy runs rank below the good one either way, because Chauvet sits 300–700 m above them. Its south-east face narrows the gap.

**Melt doesn't separate low runs.** Below about 2,000 m every aspect melts heavily in spring (3.4 mm a day), so melt distinguishes only the higher runs.

## What the results mean

- **The rule rests on more than our observations.** It comes from a physical snow model whose reanalysis (S2M) was checked against 665 snow-depth stations ([Vernay et al. 2022](https://essd.copernicus.org/articles/14/1707/2022/)). It fits a single cosine closely, and it separates three runs that altitude can't.
- **The test is small.** Val Thorens tests aspect cleanly; Serre Chevalier tests altitude. Montgenèvre's Pharo and Vallon point the same way as Val Thorens. No observation yet covers a south-facing run in good condition, or an icy north face.
- **Ice has other causes.** Traffic scrapes steep pitches to ice whichever way they face, and Grande Gargouille is a black. The 40° data could show whether steepness adds to the sun's effect.

## Open

- **How the site shows it.** Some options:
  - **An aspect-adjusted snow line.** The slider sets the snow line on north faces, and other faces need A × (1 − cos aspect) ÷ 2 more altitude to count. The piste map's fading and the km above the snow line would both follow it, and the rest of the build stays as it is.
  - **An equivalent-altitude histogram.** Bin piste km by equivalent altitude instead of altitude, or alongside it.
  - **A stat of its own:** piste km by aspect for each domain, such as a compass rose, or the share of piste facing north.
- **Where the shift is measured.** The build measures by segment, and a single segment's direction is noisy on bends and switchbacks. Run-level or smoothed aspect would be steadier.
- **Worldwide.** The data covers France and Andorra, but the site covers every ski area. Elsewhere, A could come from the latitude, with French massifs as the reference, or from sun geometry. In the southern hemisphere, the sunny faces point north, so aspect counts from the south.
- **Time of day.** The data is daily, but morning ice and afternoon slush depend on when a slope gets the sun: east faces soften first, west faces last. Sun geometry from aspect, steepness and latitude would give each run a softening time, with no further data.
- **True aspect.** A run's line gives its direction of travel, which on traverses differs from the way the slope faces. A terrain model would give the true aspect.
- **The busyness model, later.** Equivalent altitude could replace a lift's top altitude in the altitude preference (`ALT_RATIO`, [019](019-committed-laps.md)), or drive the penalty for low, sun-facing runs in [ideas-and-fixes.md](../ideas-and-fixes.md).
- **Pistes, not off-piste.** Grooming and snowmaking narrow the difference on pistes. Equivalent altitude is a signal of snow quality, not of whether there is snow.

## Alternatives considered

- **The avalanche bulletin's snow limits** (BERA, `DonneesPubliquesBRA`): the forecaster's estimate for each massif, for the current day, for north and south faces only. It would make a useful live check, but it has nothing in between and needs an API key.
- **Satellite snow cover** (Theia, Sentinel-2 at 20 m, with a terrain model): it shows snow by aspect anywhere in the Alps. But it gives no melt or depth, clouds leave gaps, and it takes far more work to get the same shift.

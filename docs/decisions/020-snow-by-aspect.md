# 020. Snow by aspect: an equivalent altitude for every run

**Status:** Proposed: accepted once deployed.

**Code:**
- [snow_aspect.py](../../snow_aspect.py): snow lines by aspect from Météo-France's snow model, A per massif, and A's line against altitude, written to [snow_aspect.json](../../snow_aspect.json).
- [.github/workflows/snow-aspect.yml](../../.github/workflows/snow-aspect.yml): the quarterly re-fit, published as the `snow-aspect-latest` release file, which the deploy uses.
- [build_stats.py](../../build_stats.py) (`run_fraction`, `area_fraction`, `a_for`, `shift_bins`): each run's aspect fraction, each domain's A, and piste km by equivalent altitude.
- [index.html](../../index.html) (`aspectOn`, `histOf`, `shiftOf`): the "Adjust for aspect" checkbox.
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

## A against latitude and altitude

The site covers ski areas from Spain to Norway, and France spans only 42.4–46.3°N, so A had to come from something every domain has. Figures are for the 35 Alpine and Pyrenean massifs, with latitudes taken as approximate massif centres (Météo-France publishes no massif outlines).

| A against | All massifs | Alps | Pyrenees |
|---|---|---|---|
| Latitude | r = +0.12 | −0.44 | −0.74 |
| Middle of the massif's altitude span | **r = +0.68**, +18 m per 100 m | +0.63 | +0.74 |
| The massif's highest point | +0.56 | +0.47 | +0.68 |
| The typical north-facing snow line | +0.02 | +0.26 | +0.48 |

- **Latitude says nothing within France.** The Pyrenees' strong figure is really west to east: the Atlantic end has the smallest A (Pays-Basque 126 m, Aspe-Ossau 191 m) and the Mediterranean end the largest (Andorra 431 m). Sun geometry does make A fall with latitude: the extra clear-sky sun on a south face is about 10% more at 37° than at 45°, and about half as much at 61–63°. But that is a prediction outside the data, not a measurement.
- **A rises with a massif's altitude.** The wet outer Alps and the Atlantic Pyrenees sit low (126–330 m), and the high, dry inner southern Alps high (430–640 m). Mont-Blanc is the exception: the highest massif, but 356 m. A probable cause, not tested: where the air is cold and dry, sunshine does most of the melting and favours south faces; where it is warm and wet, warm air and rain melt every face alike.
- **It holds for ski areas' own medians.** 74 French ski areas in 32 massifs were assigned to their massif by hand, leaving out those on massif borders. Against each area's median piste altitude, A = 18 + 0.195 × median (r = 0.51), almost the same line as the massif fit. Applied to those areas, the massif line's mean error is −1 m and its typical error 84 m: no worse than a line fitted on the areas themselves. The misses are climate: La Pierre Saint-Martin (Atlantic) has A = 126 m against about 360 m predicted, and the Queyras 640 m against about 420 m.

## Decision

- **"Adjust for aspect"**, a checkbox beside the snow line, on by default. With it on, the snow line is the snow line on north faces.
  - **Stats:** the km above the snow line count each piste at its north-face equivalent altitude.
  - **Histogram:** it becomes "Piste km by north-face equivalent altitude".
  - **Map and run profile:** each run's snow line is raised by its own shift.
  - **Links:** unticking it adds `aspect=0`.
- **A piste's shift is A × f.**
  - f = (1 − cos aspect) ÷ 2 runs from 0 for a north face to 1 for a south face. It comes from the vector sum of a run's downhill segments, so bends and switchbacks don't add noise. A piste area's f comes from its highest outline vertex to its lowest. A flat run, or one without usable elevations, gets 0.5. In the southern hemisphere aspect is measured from south: that sets which faces are shady, not how strong the effect is.
  - A = intercept + slope × the domain's median piste altitude, with no latitude term (the owner's decision). The altitude is held to the range the fit covers, so A never extrapolates. The fit on 2026-12-05 gave A = 49 + 0.164 × altitude over 1,054–2,676 m, so A runs from 222 to 488 m. Re-fits are published as `snow_aspect.json` on the `snow-aspect-latest` release; the committed [snow_aspect.json](../../snow_aspect.json) holds this first fit and is the fallback.
  - A sub-area has its own median, so its own A: Val Thorens shifts the same run more (A = 456 m) than Les Trois Vallées does (404 m).
- **The build shifts altitude bins,** not segments. Each run's bins move down by f × A, each band's length split between the two bands it then straddles. This gives `hist_eq`, `gh_eq` and `median_eq` beside `hist`, `gh` and `median_alt`, and the stats file grows from 2.6 to 4.0 MB.
- **The constants are re-fitted quarterly** over the five most recent complete winters (December to April). Only a changed line is published, as a release file the deploy downloads, so new constants need no code change. A fit giving A outside 150–700 m anywhere in its range is refused and fails the run instead. Normally only the June run changes anything. The pull-request route was dropped: GitHub doesn't let a workflow's own token open pull requests without a repository setting, and a review step adds little to a bounded, logged fit.

## Open

- **Climate.** Altitude leaves a typical error of 84 m in A, mostly wet against dry ranges. A sunshine or cloud climatology could add it, worldwide.
- **Beyond France.** Nothing measures A outside France and Andorra. Copernicus's pan-European 20 m snow cover (from 2016) with a terrain model could measure snow lines by aspect in the Scandes or the Sierra Nevada.
- **A stat of its own:** piste km by aspect for each domain, such as a compass rose, or the share of piste facing north.
- **Time of day.** The data is daily, but morning ice and afternoon slush depend on when a slope gets the sun: east faces soften first, west faces last. Sun geometry from aspect, steepness and latitude would give each run a softening time, with no further data.
- **True aspect.** A run's line gives its direction of travel, which on traverses differs from the way the slope faces. A terrain model would give the true aspect.
- **The busyness model, later.** Equivalent altitude could replace a lift's top altitude in the altitude preference (`ALT_RATIO`, [019](019-committed-laps.md)), or drive the penalty for low, sun-facing runs in [ideas-and-fixes.md](../ideas-and-fixes.md).
- **Pistes, not off-piste.** Grooming and snowmaking narrow the difference on pistes. Equivalent altitude is a signal of snow quality, not of whether there is snow.

## Alternatives considered

- **The avalanche bulletin's snow limits** (BERA, `DonneesPubliquesBRA`): the forecaster's estimate for each massif, for the current day, for north and south faces only. It would make a useful live check, but it has nothing in between and needs an API key.
- **Satellite snow cover** (Theia, Sentinel-2 at 20 m, with a terrain model): it shows snow by aspect anywhere in the Alps. But it gives no melt or depth, clouds leave gaps, and it takes far more work to get the same shift.

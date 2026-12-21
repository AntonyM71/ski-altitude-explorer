# 022. Snowmaking: how much lower a gunned run stays skiable

**Status:** Proposed: accepted once deployed.

**Builds on:** [020](020-snow-by-aspect.md) (the aspect shift, from the same Météo-France massifs and snow model family) and [021](021-mapped-snowmaking.md) (which runs have mapped snowmaking).

## Context

The site's snow line asks one question of every piste: is it high enough to hold natural snow? Decision 020 lets a piste's aspect move that answer. Snowmaking moves it too, often further, and decision 021 now tells us which runs have it. The question is whether the site should count a gunned run as skiable below the natural snow line, and by how much.

Snowmaking doesn't act like aspect. Aspect changes how much natural snow a slope holds. Snowmaking adds a machine-made base early in the season, tops it up while it's cold enough, and gives firmer snow. The owner's icy runs include gunned ones (Grande Gargouille, [observations.md](../observations.md)). So any adjustment is about whether a run has enough snow, not how good the snow is.

## Data

**Crocus-Resort.** Météo-France and Irstea extended the Crocus snowpack model, which produces the data decision 020 fits, to include grooming and snowmaking ([Spandre et al. 2016, Cold Regions Science and Technology](https://redmine.umr-cnrm.fr/attachments/download/2692/2016_Spandre_CRST_Crocus_Resort.pdf)). They checked it against measurements in four French Alpine resorts in winter 2014–15, on natural, groomed-only and groomed-plus-snowmaking slopes, and report that it "provides realistic simulations of the snowpack properties". The main uncertainty is snowmaking efficiency: the snow found on the slopes was a smaller share of the water used than the literature suggested, in every resort. Grooming in the model drives snow towards a target density of 450 kg m⁻³.

**Reliability lines with and without snowmaking.** [Spandre et al. 2019, The Cryosphere 13, 1325–1347](https://tc.copernicus.org/articles/13/1325/2019/) ran Crocus-Resort for 42 massifs of the French Alps, the French Pyrenees and the Spanish and Andorran Pyrenees:
- **Reliability:** the snow reliability line is the altitude above which a piste had at least 100 kg m⁻² of snow (about 20 cm at 500 kg m⁻³) on at least 100 days between 15 December and 15 April. Lines are given for 5, 7 and 9 winters in 10. The figures below use 7 in 10, over 1986–2005, from the SAFRAN reanalysis.
- **Snowmaking scenario:** a 30 cm base layer (150 kg m⁻²) made between 1 November and 15 December; then enough snow made to keep 60 cm on the ground; nothing made after 1 March; snow made only when the wet-bulb temperature is below −2 °C.
- **Where a line falls outside the modelled range,** it is set 150 m beyond the massif's lowest (or highest) modelled altitude.
- **Data:** "Model results are available upon request to the corresponding author." Only the paper's tables are public.

## Measurements

**S, the snowmaking shift,** is the groomed line minus the snowmaking line: how much lower a piste with snowmaking is reliably skiable. From Table A1, 7 winters in 10. "Floor" marks a snowmaking line at the paper's lower limit, where the true S is larger than shown.

| Region | Massif | Groomed line (m) | With snowmaking (m) | S (m) |
|---|---|---|---|---|
| Northern Alps | Chablais | 1410 | 670 | 740 |
| | Aravis | 1370 | 750 | 620 floor |
| | Mont Blanc | 1390 | 1050 | 340 floor |
| | Bauges | 1440 | 450 | 990 |
| | Beaufortain | 1430 | 750 | 680 floor |
| | Haute-Tarentaise | 1560 | 750 | 810 floor |
| | Chartreuse | 1490 | 680 | 810 |
| | Belledonne | 1510 | 650 | 860 |
| | Maurienne | 1550 | 620 | 930 |
| | Vanoise | 1690 | 750 | 940 floor |
| | Haute-Maurienne | 2050 | 1050 | 1000 floor |
| | Grandes-Rousses | 1790 | 750 | 1040 |
| | Vercors | 1700 | 850 | 850 |
| | Oisans | 1870 | 800 | 1070 |
| Southern Alps | Thabor | 2040 | 1350 | 690 floor |
| | Pelvoux | 2010 | 1050 | 960 floor |
| | Queyras | 2480 | 1050 | 1430 floor |
| | Dévoluy | 2030 | 1100 | 930 |
| | Champsaur | 1990 | 1050 | 940 floor |
| | Embrunnais Parpaillon | 2520 | 940 | 1580 |
| | Ubaye | 2560 | 1050 | 1510 |
| | Haut-Var Haut-Verdon | 2330 | 1230 | 1100 |
| | Mercantour | 2360 | 1280 | 1080 |
| French Pyrenees | Aspe Ossau | 1620 | 1050 | 570 |
| | Haute-Bigorre | 1730 | 1060 | 670 |
| | Aure Louron | 1860 | 990 | 870 |
| | Luchonnais | 1830 | 960 | 870 |
| | Couserans | 1620 | 1000 | 620 |
| | Haute-Ariège | 1640 | 970 | 670 |
| | Orlu St-Barthélémy | 1680 | 1230 | 450 |
| | Capcir-Puymorens | 2380 | 1310 | 1070 |
| | Cerdagne-Canigou | 2360 | 1310 | 1050 |
| Spanish and Andorran Pyrenees | Andorra | 1990 | 1130 | 860 |
| | Jacetania | 1930 | 1280 | 650 |
| | Gallego | 1900 | 1160 | 740 |
| | Esera | 2260 | 1170 | 1090 |
| | Aran | 2070 | 1140 | 930 |
| | Ribagorçana | 2200 | 1150 | 1050 |
| | Pallaresa | 2150 | 1050 | 1100 |
| | Ter-Freser | 2570 | 1320 | 1250 |
| | Cadi Moixero | 2070 | 1170 | 900 |
| | Pre-Pyrenees | 2060 | 1230 | 830 |

**By region,** median S over all massifs, and over the massifs not at the floor:

| Region | Median S | Not at the floor |
|---|---|---|
| Northern Alps | 855 m (14 massifs) | 895 m (8) |
| Southern Alps | 1,080 m (9) | 1,100 m (5) |
| French Pyrenees | 670 m (9) | 670 m (9) |
| Spanish and Andorran Pyrenees | 915 m (10) | 915 m (10) |

The paper's own summary agrees: snowmaking improves the median reliability line by "700 m in the French Pyrenees, 900 m in the Spanish and Andorran Pyrenees, 1000 m in the northern Alps, and up to 1200 m in the southern Alps". At the snowmaking line, 400–550 kg m⁻² of machine-made snow is produced each year in the Alps and 400–700 kg m⁻² in the Pyrenees, about 80 cm to 1.4 m of snow.

## Points to check a wider model against

Spandre's table covers only France and the Pyrenees. A model of S for anywhere else (proposed: fit S to the hours cold enough to make snow, using the C3S MTMSI dataset for Europe and ERA5 for the rest) needs independent points to show it isn't obviously wrong. These are the ones found so far. Most papers with more refuse automated reading.

**Tyrol, Austria** ([Steiger 2010, Climate Research 43:251](https://www.int-res.com/articles/cr2010/43/c043p251.pdf)). SkiSim 2.0 model, 1981–2000; reliable means 30 cm on 100 days in 7 winters in 10; snow is made below −5 °C, 1 November to 31 March, at up to 10 cm a day, with a 30 cm base.

| Ski area | Altitude (m) | Natural snow | With snowmaking |
|---|---|---|---|
| St. Johann in Tirol | 668–1,605, mean 1,100 | reliable at the mean | 100% of the terrain reliable |
| Patscherkofel | 903–2,247, mean 1,500 | not reliable at the mean (Foehn, dry) | 85% of the terrain reliable |
| Zillertal Arena | 1,259–2,502, mean 1,900 | reliable | 100% reliable |

The paper also cites the reliability lines behind the "150–200 m buffer" quoted in later work: natural snow above 1,050 m in the northern Alps, 1,200 m in the central Alps and 1,500 m in the southern Alps (Abegg et al. 2007), and with snowmaking above 1,000 m in Tyrol (Steiger & Mayer 2008). But its own St. Johann result is reliable down to 668 m with snowmaking, so S there is at least about 400 m.

**Australian Alps** ([Hennessy et al. 2008, Climate Research 35:255](https://www.int-res.com/articles/cr2007/35/c035p255.pdf)). Hours with a wet-bulb temperature below −2 °C, May to September, measured at each resort 1997–2002 (Fig. 8, read off the bars, ±25 h):

| Resort | Altitude of measurement (m) | Hours |
|---|---|---|
| Perisher | 1,720 | ~1,480 |
| Falls Creek | 1,642 | ~780 |
| Mt Buller | 1,720 | ~730 |
| Mt Selwyn | 1,550 | ~660 |
| Thredbo | 1,340 | ~640 |
| Mt Baw Baw | 1,460 | ~350 |
| Lake Mountain | 1,340 | ~170 |

Days with at least 1 cm of natural snow, 1979–1998 (Table 5): Thredbo 32 at 1,350 m, 113 at 1,715 m, 153 at 2,023 m; Perisher 90 at 1,605 m, 131 at 1,835 m; Mt Buller 33 at 1,383 m. With snowmaking, "snow is usually guaranteed for the opening of the season in early June". Thredbo's lower runs, near 1,350 m, have a third of a season of natural snow, so most of their season comes from snowmaking.

**White Mountains, New Hampshire, USA** ([Wilson et al. 2018, Mountain Research and Development 38:164](https://doi.org/10.1659/MRD-JOURNAL-D-17-00117)). At 728 m, north-facing, near Loon Mountain (290–930 m): about 30–37 days with a daily mean of −2 °C or below between 1 November and 25 December, 1965–2015 (Fig. 3); lower south-facing sites about 20–25. Mean daily temperature over November–February is about −6 to −8 °C. Loon runs a full season, almost entirely on snowmaking.

**How to use them**
- The cold-hours input, computed from ERA5, should come out close to the Australian hours and the New Hampshire days.
- S should be at least about 400 m at St. Johann and Thredbo, and large enough at Loon to make its runs reliable.
- **Two conventions:** Austrian and Australian work counts 30 cm and makes snow below −5 °C or −2 °C, while Spandre counts 100 kg m⁻² and makes snow below −2 °C. Spandre's groomed lines in the northern Alps (1,370–2,050 m, median 1,530 m) sit above Abegg's natural line (1,050 m), and its snowmaking lines (450–1,050 m) sit below Steiger & Mayer's (1,000 m). Both differences widen S, which may explain most of the gap between ~900 m and the 150–200 m buffer. This is a reading of the definitions, not yet tested.
- **Not found:** no usable point for Japan or New Zealand; the papers found either assume their figures or block reading.

## Where resorts put their guns

Resorts install guns where they need them to keep a run open. So how far gunned runs reach below the natural line is a check on S from our own data. It's measured on domains with many guns mapped in France, Andorra and Spain, from the build of 2026-12-21 with the guns of 2026-12-05 ([prototypes/gun_reach.py](../../prototypes/gun_reach.py)).
- **Gunned** means decision 021's flag: at least half the run within reach of a mapped gun.
- **G** is the groomed line from Table A1 for the domain's massif. The massifs were assigned by hand. Domains whose massif was unclear (Grand Massif, Megève, Valmorel, Les Trois Vallées) are left out.

| Domain | Massif | G (m) | Lowest gunned run (m) | Lowest run (m) | Reach below G (m) | Gunned km below G |
|---|---|---|---|---|---|---|
| Pra-Loup | Ubaye | 2,560 | 1,620 | 1,620 | 940 | 100% |
| Auron | Mercantour | 2,360 | 1,612 | 1,597 | 748 | 95% |
| Serre Chevalier | Pelvoux | 2,010 | 1,358 | 1,220 | 652 | 49% |
| Galibier-Thabor | Thabor | 2,040 | 1,418 | 1,409 | 622 | 57% |
| Baqueira-Beret | Aran | 2,070 | 1,510 | 1,510 | 560 | 56% |
| Val d'Allos | Haut-Var Haut-Verdon | 2,330 | 1,790 | 1,702 | 540 | 92% |
| Isola 2000 | Mercantour | 2,360 | 1,828 | 1,827 | 532 | 100% |
| Les Sybelles | Maurienne | 1,550 | 1,084 | 1,084 | 466 | 21% |
| Les Gets-Morzine | Chablais | 1,410 | 1,114 | 984 | 296 | 34% |
| Grandvalira | Andorra | 1,990 | 1,694 | 1,676 | 296 | 6% |
| Astún | Jacetania | 1,930 | 1,662 | 1,662 | 268 | 59% |
| Ax 3 Domaines | Haute-Ariège | 1,640 | 1,394 | 1,378 | 246 | 25% |
| Boí Taüll | Ribagorçana | 2,200 | 2,044 | 2,040 | 156 | 50% |

- **Gunned runs reach a median of about 530 m below G.** In 7 of the 13 domains they reach 450–940 m below.
- **The terrain runs out first.** In 10 of the 13 domains the lowest gunned run is within about 20 m of the lowest run of all. So the reach is a lower bound on what snowmaking does: the small figures (Boí Taüll, Ax, Astún, Grandvalira) are resorts whose base sits close to G.
- **Unmapped guns only add reach.** At Serre Chevalier, the lowest runs (to 1,220 m at Briançon) carry no mapped gunned run.
- **This is where guns are, not proof that the runs are reliable.** It rules out an S of 150–200 m, which only the terrain-capped Boí Taüll comes near. It doesn't show that S reaches Spandre's ~900 m, though Pra-Loup does. The lines are for 1986–2005 and have probably risen since, which would shrink each reach a little.

## Cold hours from Open-Meteo

A worldwide S needs a climate measure that can be computed anywhere. The proposal: the **cold hours**, hours with a wet-bulb temperature below −2 °C (the threshold Spandre and Hennessy use for snowmaking), averaged over November–February in the north and May–August in the south. Open-Meteo's historical API serves ERA5-Land hourly with no key. It corrects temperature to the altitude asked for, and returns wet-bulb temperature directly.

The Copernicus route (the MTMSI dataset) was the first choice, but the Climate Data Store's sign-up bot check blocked the owner. It stays as a later refinement.

**Against the Australian measurements.** Hennessy's hours (Fig. 8) against Open-Meteo at the same altitudes and years ([prototypes/coldhours_check.py](../../prototypes/coldhours_check.py)) disagreed by factors of 0.48 to 2.67, and the order of the resorts changed. The New Hampshire days (Wilson Fig. 3) came out close: 30 a season on average, 34 in 1965–74 and 25 in 2006–15, against a published trend from about 37 to 30.

**Against real thermometers.** The Australian miss could be Open-Meteo's fault, or the comparison's: the coordinates were approximate, and the published hours came from resort loggers in other years. So Open-Meteo was checked hour by hour against the observations of 145 mountain weather stations (Meteostat, CC BY-NC 4.0). The comparison covers the 2021–2024 snowmaking seasons and uses only hours both sources have ([prototypes/coldhours_stations.py](../../prototypes/coldhours_stations.py)). Two samples:
- stations of 900 m or higher in skiing countries, spread over altitude;
- the station nearest each ski area of 10 km or more, within 20 km.

| Stations | Count | Open-Meteo cold hours within ±30% |
|---|---|---|
| With 500+ observed cold hours a season | 127 | 115 (91%); 124 within ±50% |
| Nearest a ski area, 500+ hours | 64 | 56 (88%) |
| Australian ski areas | 8 | 6 |
| Under 500 hours (marginal climates) | 18 | few: small counts swing on small errors |

The typical error in wet-bulb temperature is 0.6 °C. Where Open-Meteo misses, it follows two patterns:
- **Too warm in enclosed valleys and basins**, where cold air collects on clear nights and a 9 km grid can't see it. Thredbo Village is +1.5 °C, with a third of the real hours; Truckee and South Lake Tahoe are +2.4 to +2.9 °C; Krasnaya Polyana (below Rosa Khutor) and Florina are also low.
- **Too cold on high, exposed summits:** a median of −1.0 °C at 1,800–2,300 m. Few hours change there, because they're cold most of the winter anyway. Cairngorm and Kopaonik come out most too cold.

At Mt Buller, Open-Meteo matched the real station (916 hours against 924). So the earlier factor of two came from the comparison with Hennessy, not from Open-Meteo.

**What it means for S.** Cold hours from Open-Meteo are good enough at most ski areas worldwide, to within about ±30%, and ±50% at worst outside enclosed basins. That error sits in S's predictor, not in S itself. Enclosed valley bottoms, the Australian high country (slightly warm) and marginal climates are the known weak spots. Weather data by Open-Meteo.com (CC BY 4.0), from Copernicus ERA5-Land; observations from Meteostat.

## S from cold hours

The fit comes from [snowmaking_shift.py](../../snowmaking_shift.py). Cold hours are averaged over the 1986–2005 winters, at each massif's natural line G and its approximate centre. It's fitted on the 32 massifs whose snowmaking line isn't at Spandre's floor:

**S = −21 + 0.464 × cold hours**, r = 0.85, with a typical error of ±132 m.
- The cold hours fitted run from 1,116 to 2,814. S is held at the end values outside that range, never extrapolated: from about 500 m (Aspe-Ossau, the mild western Pyrenees) to about 1,280 m (Embrunnais, the cold, dry southern Alps).
- **By region:** the northern Alps come out 80 m too high on average; the other three regions are within ±30 m.
- **The 10 floor massifs** (S only a minimum): the fit is at or above the minimum in 9. Queyras is 185 m under it, and its neighbours Ubaye and Embrunnais are 250–300 m under their exact S. So the fit runs low at the cold, dry, high end of the southern Alps.
- **G alone** predicts S less well (r = 0.74, ±167 m). G is also unknown outside France, while cold hours can be computed anywhere.

## The fit against the checks

From [prototypes/shift_checks.py](../../prototypes/shift_checks.py), with cold hours at each place's natural line:

| Check | G (m) | Cold hours | S (m) | S needs to be at least (m) | Passes |
|---|---|---|---|---|---|
| Thredbo, lower runs | ~1,700 | 889 | 497 | 350 | yes |
| St. Johann in Tirol | ~1,100 | 1,997 | 905 | 432 | yes |
| Loon Mountain, G 900 / 1,200 / 1,500 m | — | 2,416–2,737 | 1,100–1,249 | 610–1,210 | yes, at each |
| The 13 gun-reach domains | 1,410–2,560 | 1,361–2,783 | 610–1,270 | 156–940 (their reach) | yes, all |

- **Thredbo:** its cold hours are below the fitted range, so S is held at the range's end. Open-Meteo also runs warm in the Australian high country, so the true hours, and S, are probably somewhat higher.
- **Loon:** its runs reach 290 m, so G − S must fall below 290 m. That holds for any natural line up to 1,500 m.
- **The gun-reach domains** lie in the massifs the fit was trained on, so they aren't an independent test. S exceeds every reach, with at least 225 m to spare.
- **Patscherkofel points the other way.** Its natural line is above its 1,500 m mean; at G ≈ 1,600 m, S ≈ 1,080 m. Its whole area (903–2,247 m) would then count as reliable with snowmaking, where Steiger finds 85% of the terrain. Spandre's scenario has no limit on capacity or water, and Steiger's model has both. So S here is the most snowmaking can do, and a real resort may do somewhat less.
- **What these checks can show:** most of them only rule out an S that's too small. The only sign the fit might be too large is Patscherkofel, and that's mild.

## What the results mean

- **S is large.** It runs from about 500 m in mild, damp places to about 1,280 m in cold, dry ones, two to three times the aspect shift (A, 220–490 m). In most resorts, a gunned run counts as skiable wherever the snow line sits within about a kilometre above it. The adjustment acts almost like an on/off switch for gunned runs, not a fine correction.
- **S is the most snowmaking can do.** Spandre's scenario has the whole piste equipped and no limit on water or capacity. A real run gets that only where its guns cover it; decision 021's flag (at least half the length within 75 m of a gun) is the closest approximation we have. Patscherkofel hints that a real resort may do somewhat less.
- **S is about snow quantity over the season,** not quality or today's conditions. It says nothing about ice, and snowmaking stops at 1 March in the scenario, so spring isn't covered.
- **Uneven mapping would decide any ranking.** Only resorts whose guns are mapped gain S. Decision 021 found Grandvalira and Serre Chevalier well mapped, and Val Thorens (66 guns mapped against about 395) and Tignes (46 against about 430) mostly unmapped. With shifts this large, rankings would reward mapping, not snowmaking.
- **The fit is fixed; the cold hours are not.** The constants come from one paper's 1986–2005 simulations and can't be re-fitted without new managed-snow data. The cold hours can be recomputed for any place and any recent winters.

## Decision

1. **S comes from cold hours:** S = −21 + 0.464 × cold hours, where cold hours are the mean hours per snowmaking season with a wet-bulb temperature below −2 °C. The season is November–February in the north and May–August in the south.
   - Hours are held to the fitted range (1,116–2,814), so S stays within about 500–1,280 m. It is never extrapolated, the way aspect holds altitude.
   - The constants are committed in [snowmaking_shift.json](../../snowmaking_shift.json), written by [snowmaking_shift.py](../../snowmaking_shift.py).
2. **One S per domain,** from the cold hours at the domain's median piste altitude over the 10 most recent complete winters, from Open-Meteo (ERA5-Land, corrected to that altitude).
   - The fit uses hours at the natural line, but on the page the natural line is the reader's slider, and recomputing for every position would cost a request per domain per altitude. The median altitude follows decision 020's choice for A.
   - Only domains with mapped snowmaking need an S: about 150 of 4,902.
   - **Few calls:** one Open-Meteo request per such domain, cached and published like the snow guns: in the quarterly data refresh, not at every deploy. A refresh fetches only domains new to snowmaking. A domain is fetched again only when its 10 winters are more than a few years old. The page makes no calls; it reads S from the build's output.
3. **One "Snowmaking" checkbox, off by default** (the owner's decision, 2026-12-21). Decision 021's outline checkbox, which was on by default, becomes this checkbox. Ticked, it outlines every run with decision 021's flag and counts that run as if the snow line were its domain's S lower. That applies everywhere the site uses the snow line: the domain statistics and their ranking (with the grade filters), the map, the run profile and the histogram. So the map and the statistics always agree, as with aspect.
   - **The cost:** uneven mapping then moves the ranking. A resort whose guns aren't mapped gains nothing and ranks below one with the same guns mapped. That's why the box is off by default, and why the About box says runs with no guns mapped gain nothing.
   - Shared links carry `sm=1` when it's on. Older links with `sm=0` still open with it off.
4. **With "Adjust for aspect" also ticked,** the two shifts add. S was fitted on groomed pistes regardless of aspect, so this counts a sunny gunned run as less reliable than a shady one, which is right in direction. The size of that combination is untested.
5. **The page's words:** "kept open by snowmaking in most winters, if the guns run". It never says "open today". The About box explains that S is the most snowmaking can do, and that runs with no guns mapped gain nothing.
6. **Credits:** Spandre et al. 2019 for S; Open-Meteo.com (CC BY 4.0) and Copernicus ERA5-Land for the cold hours.

The checkbox, the quarterly job that fetches each domain's cold hours, the build step and before-and-after maps are specified in the OpenSpec change `snowmaking-shift`.

## Open

- **Opening records.** Records of low gunned runs open on days when the natural line was above them would test S directly. No historical source has been found.
- **Ice.** The owner's observations suggest gunned runs are icier. That needs its own evidence and treatment.
- **Copernicus refinements** (C1–C6 in [the research plan](../superpowers/plans/2026-12-21-snowmaking-shift-research.md)). MTMSI would give a model-computed S for every European region, and test whether the 150–200 m buffer in older Alpine work is down to definitions. It's blocked by the Climate Data Store's sign-up, and its documentation says it will be removed, so it should be downloaded at the first chance.
- **The predictor's altitude.** Hours at G − 300 m weren't tried (the owner's call, 2026-12-21). Nor was whether S changes much between a domain's median altitude and its natural line.
- **Weak spots of the cold hours:** enclosed valley basins (Open-Meteo too warm: Tahoe, Thredbo Village), the Australian high country (slightly warm) and marginal climates. Below the fitted range, S is held at about 500 m, which the Thredbo check suggests is conservative.
- **Overstatement.** S assumes unlimited capacity. A cap per domain, for example from guns per km, would need evidence on what real systems achieve.

## Alternatives considered

- **A single S for everywhere** (about 900 m): simpler, but it hides a range of 450–1,580 m across massifs.
- **Per-massif S from Spandre's table, regional medians elsewhere:** exact inside France and the Pyrenees, but a guess everywhere else, and wrong at the floor massifs.
- **S from the natural line's altitude G:** r = 0.74 against 0.85, and G isn't known outside France.
- **A separate map layer** ("kept open by snowmaking") instead of a shift: it keeps the questions apart, but the owner chose the shift, which works like aspect.
- **A separate "Count snowmaking" checkbox, kept out of the rankings** (this decision's first version, 2026-12-21): it kept uneven mapping out of the ranking, but the map and the statistics disagreed while it was ticked, and there were two checkboxes for one idea.
- **Copernicus MTMSI as the main source:** the first choice, blocked by the Climate Data Store's sign-up. Kept as a refinement.

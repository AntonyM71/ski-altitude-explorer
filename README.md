# Ski Altitude Explorer

Ski domains ranked by how much of their piste sits above a snow line you choose.

A resort can advertise 250 km of pistes that are mostly low, while a smaller one has far more of its skiing up high. This site measures piste length by altitude for every ski area in [OpenSkiMap](https://openskimap.org), to find domains that are both big and likely to have snow early and late in the season.

**Live site:** https://antonym71.github.io/ski-altitude-explorer/

## What's on the page

The page is split in two.

**Left: every domain that matches your filters** (region, countries, minimum size, linked domains, bus links, piste grades, and "Adjust for aspect", on by default)

- **Size against high piste**: total piste km against km above the snow line, on one square scale so the diagonal is a true 45°. Dots are coloured by median altitude, and dotted lines mark 25%, 50% and 75% of piste above the snow line. Scroll to zoom, drag to pan.
- **Index**: the same domains ranked by km above the snow line, with an altitude profile strip per row.

**Right: the selected domain**

- **Title card**: km above the snow line, share, measured km, median altitude and top lift.
- **Piste map** (MapLibre): pistes in grade colours, faded below the snow line, over altitude-coloured relief with hillshading. Lifts are drawn in piste-map convention. Click a piste for its elevation and gradient profile.
- **Piste km by altitude**: a histogram in 100 m bands, as one total or stacked by grade. With "Adjust for aspect" on it becomes **Piste km by north-face equivalent altitude**. Drag the orange line to move the snow line.

On a computer the piste map fills the page behind frosted glass windows. Each window can be minimised to its title bar or expanded to full screen, and the map's own expand button moves the other windows aside. The snow line can be changed from any expanded view.

## How it's measured

1. Every operating downhill piste in OpenSkiMap is a line with an altitude at each vertex.
2. Each line is split into vertex-to-vertex segments. Each segment's horizontal length is measured with `pyproj.Geod`.
3. The length is added to the 100 m altitude band of the segment's midpoint, for every ski area the run belongs to.
4. A domain's total is the sum of its bands, and "km above the snow line" is the sum of the bands at or above it. Because the full histogram is stored, the snow line can move in the browser without rebuilding.

**Pistes mapped only as an area.** Some pistes are mapped as an outline of the slope with no line down it; in a few resorts, such as Cairngorm, almost every piste is. An area counts as its own piste when less than 40 m of a counted run lies within 15 m of its outline; otherwise the run already covers it. Its length is estimated as the long side of a strip with the same area and perimeter, `(P/2 + sqrt((P/2)² − 4A)) / 2`, and spread evenly over the altitude between the outline's lowest and highest point. Checked on about 1,100 areas that do have a single run along them, this estimate's median is 1.03 times the run's length, and 95% fall within 25%. The map draws these pistes as filled areas.

**Excluded:**

- ski routes, freeride and backcountry runs;
- runs with no ski area.

Elevation spikes, where a segment is steeper than about 63°, and implausible negative elevations are dropped.

**Grades** map OpenSkiMap's difficulty onto European colours: novice is green, easy blue, intermediate red, and advanced, expert or extreme black. Anything else is ungraded. North American and Japanese conventions differ, so a blue there isn't the same as a blue in the Alps.

**The snow line** is a single altitude. With "Adjust for aspect" on (the default), it is the snow line on north faces, and each piste counts at its north-face equivalent altitude ([decision 020](docs/decisions/020-snow-by-aspect.md)):

- **A piste's shift** is A × (1 − cos aspect) ÷ 2. Aspect comes from the direction of the run's downhill segments, measured from north (from south in the southern hemisphere), so a south face drops by A and an east or west face by half of it.
- **A** is how much higher a south face's snow line sits than a north face's. It rises with a domain's median piste altitude: A = intercept + slope × altitude, with the altitude held to the range the fit covers. The current line is the `snow_aspect.json` published with the [snow-aspect-latest release](https://github.com/AntonyM71/ski-altitude-explorer/releases/tag/snow-aspect-latest), or the committed [snow_aspect.json](snow_aspect.json) until a re-fit has been published (a south face counts roughly 220–490 m lower). It is fitted to Météo-France's snow model (*Données de Modèle de Simulation Nivologique*, Licence Ouverte 2.0) by `snow_aspect.py`, and re-fitted quarterly.
- **What it leaves out:** glaciers, snowmaking, time of day, and climate beyond altitude.

**Mapped snowmaking** comes from the snow guns mapped in OpenStreetMap (`man_made=snow_cannon`, about 12,000 worldwide), fetched quarterly ([decision 021](docs/decisions/021-mapped-snowmaking.md)):

- **A run's guns** are those within 40 m of its line. Each covers 75 m either way along the run, and a run has **mapped snowmaking** when at least half its length is covered.
- **On the site:** the "Snowmaking" checkbox (on by default) outlines those runs on the piste map in ice-cyan. A run's popup gives its guns and coverage, and a domain's statistics give its mapped-snowmaking km and the number of guns mapped.
- **What it can't say:** many resorts' guns are only partly mapped, so a run without mapped snowmaking may still have it. The site says "no snowmaking mapped", never "no snowmaking". Only 156 domains have any guns mapped.

### Why sizes differ from resort brochures

The figures here are usually lower than published piste km, sometimes by a lot. Resorts measure in different ways:

- some count ski routes;
- some measure length along the slope rather than on the map;
- some count wide pistes as several runs;
- some quote a whole lift pass that covers unlinked valleys.

This site uses the horizontal length of what is mapped in OpenStreetMap, measured the same way everywhere. Use it to compare domains with each other, not with brochures.

### Linked domains and pass networks

Domains come from OpenSkiMap, which lists both linked areas (Les Trois Vallées) and the resorts inside them (Méribel, Val Thorens). The build marks area B as a sub-area of A when at least 80% of B's runs are also in A. "Linked domains" then shows just the top level.

OpenSkiMap doesn't group every linked domain; the Via Lattea, for example, exists only as its separate resorts. So the build also joins top-level areas that touch: where a run or lift of one ends within 30 m (`SNAP_M`) of a run or lift of another, or a run is tagged to both. Links chain, so Montgenèvre, Claviere, Sansicario, Sestriere and Sauze d'Oulx become one domain. Each joined set becomes a new domain holding every run and lift of its members once, with the members as its sub-areas. It takes a name from `LINKED_NAMES` if one of its members is listed there (for example "Sestriere" gives "Via Lattea"), otherwise its largest member's name, or the first few names joined. The build prints every joined set so they can be checked.

Lift-pass networks of unlinked valleys would otherwise top the ranking. These are listed by hand in `PASS_NETWORKS` in `build_stats.py` (currently Dolomiti Superski and Ski amadé). They are never treated as a parent, and are hidden in the linked view.

**Bus-linked domains** ([decision 023](docs/decisions/023-bus-linked-domains.md)) are linked domains a short, frequent ski bus apart on one lift pass, such as Chamonix's areas. They are listed by hand in `BUS_LINKS` in `build_stats.py`, each with the OpenSkiMap names of the ski areas it joins; a listed ski area brings in the whole linked domain it belongs to. Each becomes a domain holding every run and lift of its members once. The members stay linked domains. The "Count bus links" checkbox (off by default, `bus=1` in a shared link) shows each bus-linked domain in its members' place. The build reports listed names it can't find, and stops on a name shared by two ski areas. Bus-linked domains get no busyness, since skiers can't move between their members on the network.

### Regions

Each domain gets one region from its first listed country and its centre point (`region_of` in `build_stats.py`). Europe is split into mountain regions such as the Alps, Pyrenees, Nordics and Carpathians. The Alps use a rough bounding box, so the Jura falls under Central European Uplands.

## Running it locally

You need [uv](https://docs.astral.sh/uv/).

```sh
uv run python fetch.py          # download OpenSkiMap runs, ski areas and lifts into data/raw/ (about 1 GB, once)
uv run python build_stats.py    # build data/ski_area_stats.json and data/runs/ (about two minutes)
uv run python -m http.server    # then open http://localhost:8000/
```

`build_stats.py` reads `snow_aspect.json`: the committed copy locally, or the latest published re-fit when the site deploys. `uv run python snow_aspect.py` re-fits it (optional, about 70 MB of downloads).

`build_stats.py` also reads `data/snow_cannons.json` if it exists. `uv run python snow_cannons.py` fetches it (optional, one Overpass query); without it, the site has no snowmaking information.

`fetch.py` reuses files it has already downloaded. Pass `--force` to download them again. If the connection drops partway through a file, it retries that file up to five times. OpenSkiMap rebuilds its exports daily, so there's no need to re-download often.

## Project layout

| File | What it does |
|---|---|
| `fetch.py` | Downloads `runs.geojson`, `ski_areas.geojson` and `lifts.geojson` from `tiles.openskimap.org` into `data/raw/`. |
| `build_stats.py` | Streams the GeoJSON line by line. It writes `data/ski_area_stats.json` (about 4 MB): for each area, its altitude histogram, per-grade histograms, the same by north-face equivalent altitude, sub-area parent, region, top lift and other figures. It also writes `data/runs/<area id>.json` (34 MB in total), the simplified run and lift lines the map loads for one domain at a time. |
| `snow_aspect.py`, `snow_aspect.json` | The aspect-adjusted snow line's constants: `snow_aspect.py` downloads Météo-France's snow model into `data/nivo/` and fits A against altitude; `snow_aspect.json` is the result the build reads. The committed copy is the fallback; re-fits are published as a release file instead of changing the code. |
| `snow_cannons.py` | Fetches every snow gun mapped in OpenStreetMap through the Overpass API into `data/snow_cannons.json`, retrying a busy server and refusing an implausibly small result. |
| `index.html` | The whole site: a static page with no build step. It loads MapLibre GL from unpkg and fonts from Google Fonts. |
| `.github/workflows/deploy.yml` | Rebuilds and deploys to GitHub Pages, adding the last published busyness set if there is one. |
| `busyness/` | The busyness model's structure half (Python): for each domain with at least 30 km of piste and 5 lifts, its run and lift network, villages and sectors, written to `data/busy/<domain id>.json`. See [busyness/README.md](busyness/README.md). |
| `busyness-engine/` | The busyness model's behaviour half (JavaScript, no build step): a simulated day of skiers lapping, commuting and going home, and the views taken from it. It runs in the browser when a visitor turns on the experimental overlay, and in Node for tests (`node --test`, including the observation checks). `bin/run.mjs` prints a domain's busiest runs and lifts; `bin/diagnose.mjs` writes charts of the model's state; `bin/mapdiff.mjs [domain names]` writes `data/mapdiff.html`, maps of the overlay before (the last commit's engine) and after (the working copy), for every model change. |
| `.github/workflows/busyness.yml` | Weekly: rebuilds changed domains' structure files and publishes the set as assets of the `busyness-latest` release, then triggers a deploy. |
| `.github/workflows/snow-aspect.yml` | "Quarterly data refresh", two independent jobs. **refit** re-runs `snow_aspect.py`; if the fitted line changed, it publishes `snow_aspect.json` to the `snow-aspect-latest` release and triggers a deploy, and it refuses an implausible fit (A outside 150–700 m). **cannons** runs `snow_cannons.py`, publishes `snow_cannons.json` to the `snow-cannons-latest` release and triggers a deploy. |
| `.github/workflows/test.yml` | On every push and pull request: `ruff`, `pytest` and the engine's tests. |
| `prototypes/busyness_review.html` | A review map for checking the busyness model: open `?d=<domain id>` on a local server from the repository root. |
| `openspec/` | Specifications ([OpenSpec](https://openspec.dev/)): what the busyness model must do, and changes to it. |
| `docs/decisions/` | Decision records: why linked domains are joined, how piste areas are measured, and how the busyness model works. |
| `docs/observations.md`, `docs/known-issues.md`, `docs/ideas-and-fixes.md` | Observations from skiing that the busyness model is checked against; open problems in the model, by priority; and ideas, map-data fixes and linked-domain issues. |

`data/` is git-ignored. The data is never committed; the workflow builds it fresh on every run.

## Deployment

The workflow runs:

- on every push to `main`;
- every Monday at 04:17 UTC;
- on demand, from **Run workflow** in the Actions tab.

Each run downloads the OpenSkiMap data, the latest published snow aspect constants and snow guns, runs `build_stats.py`, copies `index.html` and `data/` into a temporary site folder, and deploys it with GitHub Pages. GitHub Pages is set to deploy from **GitHub Actions** in the repository settings.

`build_stats.py` stops with an error if it finds fewer than 3,000 ski areas or no Les Trois Vallées, so a broken download can't replace the live site.

The raw OpenSkiMap download is cached for the current ISO week, so pushes during the week reuse it instead of downloading about 1 GB again. The Monday run falls in a new week and fetches fresh data. A build that runs for more than 45 minutes is stopped.

Pages can be shared with their current view: the address bar keeps the selected domain, snow line, aspect adjustment, snowmaking outline, filters, grade switches, histogram view, sort, plot zoom and map position in the query string, and the **Share** button copies that link (or opens the share sheet on phones).

## Known issues and next steps

- **Joining touching resorts can over-join.** Two resorts whose pistes meet, or that share a valley lift or train, are joined even if most skiers treat them as separate. The build prints every joined set for review.
- **Pistes mapped only as areas have an estimated length.** On areas that do have a run along them, the estimate is within 25% of the run's length 95% of the time, but a branching or very irregular area can be further off.
- **A domain's region comes from its first listed country,** so a few cross-border domains sit in a neighbouring region.
- **Grade colours use the European convention everywhere.**
- **One theme:** the glass style is dark only.

## Fixing or adding data

All pistes and lifts come from [OpenStreetMap](https://www.openstreetmap.org), via [OpenSkiMap](https://openskimap.org). If a piste is missing, misnamed or has the wrong grade, fix it in OpenStreetMap. The [piste mapping guide](https://wiki.openstreetmap.org/wiki/Piste_Maps) explains the tagging. Changes reach OpenSkiMap within about a day, and this site picks them up at the next weekly rebuild.

## Credits and licences

- **Piste, lift and ski area data:** © [OpenSkiMap](https://openskimap.org) and [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the [Open Database Licence (ODbL)](https://opendatacommons.org/licenses/odbl/).
- **Snow guns:** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the ODbL, through the [Overpass API](https://overpass-api.de).
- **Map tiles:** [OpenFreeMap](https://openfreemap.org) and [OpenMapTiles](https://openmaptiles.org).
- **Terrain:** [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/).
- **Map rendering:** [MapLibre GL JS](https://maplibre.org).
- **Reference:** [dhimmel/openskistats](https://github.com/dhimmel/openskistats) was a useful reference for working with OpenSkiMap data.

The code doesn't have a licence yet.

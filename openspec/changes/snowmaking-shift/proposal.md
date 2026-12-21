# Proposal

## Why

The site flags runs with mapped snowmaking (decision 021) but its snow line ignores them, so a gunned run below the natural line shows as closed. Decision 022 fitted a shift S, how far below the natural line snowmaking keeps a groomed run open in most winters, to a cheap climate measure (cold hours), so it can now be applied worldwide with one weather request per gunned domain.

## What Changes

- A third job in the quarterly data refresh fetches each gunned domain's cold hours from Open-Meteo and publishes them as a release file (`snow-coldhours-latest`). It fetches only domains that are new, stale, or whose median altitude has moved, and it can stop part-way under Open-Meteo's rate limit and resume on the next run.
- The deploy downloads the published cold hours. The build turns them into one S per domain with the committed fit (`snowmaking_shift.json`) and writes S plus histogram variants with the flagged runs counted S higher.
- The existing "Snowmaking" checkbox becomes off by default, and when ticked it both outlines flagged runs and applies S to them everywhere the snow line is used: statistics, ranking, map, run profile and histogram. With "Adjust for aspect" also ticked, the two shifts add. **BREAKING** for shared links: outlines are no longer on by default, and the setting is carried as `sm=1` when on (an old `sm=0` still means off).
- The About box explains S and its limits and credits Spandre et al. 2019 and Open-Meteo / ERA5-Land. It no longer says the snow line ignores snowmaking without qualification.

## Capabilities

### New Capabilities
- `snowmaking-shift`: the cold hours fetched and published quarterly, S per domain from them, and the opt-in view that counts gunned runs as kept open below the natural snow line.

### Modified Capabilities
- `mapped-snowmaking`: the outline checkbox becomes off by default and also counts S; the About box no longer says the snow line ignores snowmaking when the box is ticked.

## Impact

- **Code:** `snowmaking_shift.py` (a `--domains` mode that fetches and writes the per-domain hours), `build_stats.py` (S and the `_sm` histograms), `index.html` (checkbox, shift, histogram, About, URL parameter).
- **Workflows:** `.github/workflows/snow-aspect.yml` gains a `coldhours` job, and `deploy.yml` gains a download step.
- **External API:** Open-Meteo's archive API, from the quarterly job only. The page makes no calls. Its free tier's hourly limit means the first fill of about 190 domains needs several runs.
- **Data:** a new release asset `snow_coldhours.json`. `data/ski_area_stats.json` gets new fields only for domains with S (about 190 of 5,351), so the file grows a little.
- **Docs:** decision 022 item 3 already records one checkbox counted in the rankings; 022 becomes Accepted once deployed.

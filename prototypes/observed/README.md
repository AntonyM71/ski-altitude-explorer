# Observed skiing

Exploratory scripts that measured pace, waits and queues from the owner's tracked ski days, to calibrate the busyness
model (decision 018). Standard library only, no tests.

The tracks are personal data. They are read from `data/slopes_data/` and everything these scripts write goes to
`data/observed/`; `data/` is git-ignored. Only aggregates go into the docs.

Run from the repo root, in this order:

```sh
python -m prototypes.observed                                   # data/slopes_data -> data/observed/sessions.json, days.json
python prototypes/observed/queues.py . data/observed/queues.html # lift waits: queues.html, waits.json, budgets.json
python prototypes/observed/kpis_obs.py .                         # observed KPIs -> data/observed/kpis_obs.json
node prototypes/observed/kpis_model.mjs .                        # the model's KPIs -> data/observed/kpis_model.json
```

`queues.py` also needs the map geometry in `data/runs/` and `data/domains.json` (from the main pipeline), and
`kpis_obs.py` and `kpis_model.mjs` read the test domains' structure files in `tests/fixtures/busyness/domains/`.

| File | What it does |
| --- | --- |
| `sources.py` | Reads Slopes exports, the Paradiski app's database and Apple Health exports into one `Session` format |
| `days.py` | One record per local date, from the source that saw the most of it |
| `kpis.py` | A day's lift rides, breaks and lunch from its track alone |
| `queues.py` | Matches rides to mapped lifts, and classifies each wait at a lift's bottom |
| `kpis_obs.py` | Pace, lap and queue KPIs from the tracks, with the model's times for the same lifts and descents |
| `kpis_model.mjs` | The same KPIs from the simulated day; `RUN`, `LIFT` and `POP` scale run times, rides and skiers |

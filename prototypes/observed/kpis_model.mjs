// Exploratory: the tuning KPIs from the simulated day, by day window, for the test domains with tracks.
// usage: node prototypes/observed/kpis_model.mjs <repo root> [engine src dir]
// Env: RUN, LIFT and POP scale run times, lift ride times and skiers (default 1); OUT names the file written to
// data/observed/ (default kpis_model.json).
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const [ROOT, SRC = join(process.argv[2], "busyness-engine/src")] = process.argv.slice(2);
const imp = (f) => import(pathToFileURL(join(SRC, f)));
const { run } = await imp("index.js");
const { network } = await imp("graph.js");
const { pulls } = await imp("laps.js");
const P = JSON.parse(readFileSync(join(ROOT, "busyness-engine/src/params.json"), "utf8"));
const DOMAINS = { "GrandValira / Canaro": "grandvalira", "Les Trois Vallées": "les-trois-vallees", "Tignes - Val d'Isère": "tignes-val-d-isere" };
const WAIT_S = 40; // loading, inside each lift link (busyness/params.py)

const out = {};
for (const [label, file] of Object.entries(DOMAINS)) {
  const s = JSON.parse(readFileSync(join(ROOT, "tests/fixtures/busyness/domains", file + ".json"), "utf8"));
  const RUN = +(process.env.RUN || 1), LIFT = +(process.env.LIFT || 1), POP = +(process.env.POP || 1);
  for (const l of s.links) { if (l.k === "run") l.rt *= RUN; if (l.k === "lift") l.rt = WAIT_S + (l.rt - WAIT_S) * LIFT; }
  for (const v of s.villages) v.skiers *= POP;
  const r = run(s, P);
  const net = network(s);
  const { L, N, outs, z } = net;
  const lifts = L.map((l, i) => i).filter((i) => L[i].k === "lift");
  const flow = r.links.day; // boardings an hour, day window
  const wait = r.waits.day; // seconds beyond loading
  const tot = lifts.reduce((a, i) => a + flow[i], 0);
  const wsum = (f) => lifts.reduce((a, i) => a + flow[i] * f(i), 0) / tot;
  // boarding-weighted quantiles of wait
  const byWait = lifts.map((i) => [wait[i] / 60, flow[i]]).sort((a, b) => a[0] - b[0]);
  const q = (p) => { let acc = 0; for (const [w, f] of byWait) { acc += f; if (acc >= p * tot) return w; } return byWait.at(-1)[0]; };
  // Next lift is the same lift: absorption from each lift's top, with the day's waits, lapping skiers only.
  const pull = pulls(net, P, wait, { altitude: true });
  const idx = new Map(lifts.map((i, k) => [i, k]));
  const K = lifts.length;
  const absorb = Array.from({ length: N }, () => new Float64Array(K));
  for (let sweep = 0; sweep < 6; sweep++) {
    for (let n = N - 1; n >= 0; n--) {
      const row = new Float64Array(K);
      let t = 0;
      for (const i of outs[n]) {
        if (L[i].a === L[i].b || pull[i] <= 0 || L[i].k === "download") continue;
        t += pull[i];
        if (L[i].k === "lift") row[idx.get(i)] += pull[i];
        else { const b = absorb[L[i].b]; for (let k = 0; k < K; k++) row[k] += pull[i] * b[k]; }
      }
      if (t > 0) { for (let k = 0; k < K; k++) row[k] /= t; absorb[n] = row; }
    }
  }
  const bottoms = lifts.map((i) => z[L[i].a]).sort((a, b) => a - b);
  const rank = (i) => bottoms.filter((x) => x < z[L[i].a]).length / Math.max(1, bottoms.length - 1);
  const ridesPerH = tot / r.report.population;
  const rideMin = wsum((i) => (L[i].rt - WAIT_S) / 60);
  const waitMin = wsum((i) => wait[i] / 60);
  out[label] = {
    "rides per hour active": ridesPerH,
    "lift vertical per hour active, m": wsum((i) => z[L[i].b] - z[L[i].a]) * ridesPerH,
    "lap, median min": 60 / ridesPerH,
    "  riding, median min": rideMin,
    "  descent, median min": 60 / ridesPerH - rideMin - waitMin - WAIT_S / 60,
    "  wait, median min": waitMin + WAIT_S / 60,
    "lap, mean min (active time per ride)": 60 / ridesPerH,
    "  descent, mean min": 60 / ridesPerH - rideMin - waitMin - WAIT_S / 60,
    "descent, s per 100 m vertical": (60 / ridesPerH - rideMin - waitMin - WAIT_S / 60) * 6000 / wsum((i) => z[L[i].b] - z[L[i].a]),
    "queue wait, median min": q(0.5) + WAIT_S / 60,
    "queue wait, 90th pct min": q(0.9) + WAIT_S / 60,
    "boardings waiting 5+ min, %": 100 * byWait.filter(([w]) => w + WAIT_S / 60 >= 5).reduce((a, [, f]) => a + f, 0) / tot,
    "next lift is the same lift, %": 100 * wsum((i) => absorb[L[i].b][idx.get(i)]),
    "lift bottom altitude rank (0 lowest, 1 highest)": wsum(rank),
    "queuing at noon, %": (100 * r.report.noon.queued) / r.report.population,
  };
}
writeFileSync(join(ROOT, "data/observed", process.env.OUT || "kpis_model.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));

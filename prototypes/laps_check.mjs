// Exploratory check of committed laps (decision 019) on the four test domains: how lapping skiers move on from a lift
// top, against the owner's tracks, plus queues, getting home and the named lifts.
//   PARAMS='{"ALT_RATIO":1}' node prototypes/laps_check.mjs [--json out.json]
import { readFileSync, writeFileSync } from "node:fs";
import { network } from "../busyness-engine/src/graph.js";
import { run } from "../busyness-engine/src/index.js";

const root = new URL("../", import.meta.url);
const P = { ...JSON.parse(readFileSync(new URL("busyness-engine/src/params.json", root), "utf8")), ...JSON.parse(process.env.PARAMS || "{}") };
const NAMED = {
  "tignes-val-d-isere": ["Daille", "Funival", "Grande Motte", "Tommeuses"],
  "serre-chevalier": ["TCD4 Aravet", "Casse du Bœuf", "Cucumelle"],
  "les-trois-vallees": ["Plein Sud", "Funitel 3 Vallées"],
  grandvalira: ["TC8 Soldeu", "TC10 Tarter", "TSD4 Tarter"],
};

const out = {};
for (const [d, names] of Object.entries(NAMED)) {
  const s = JSON.parse(readFileSync(new URL(`tests/fixtures/busyness/domains/${d}.json`, root), "utf8"));
  const t = performance.now();
  const r = run(s, P);
  const secs = (performance.now() - t) / 1000;
  const net = network(s);
  const { L, z } = net;
  // The next lift from a lift top: each day departure from a junction that's a lift's top, shared over the lifts
  // ending there by their day boardings. Tracks: within 150 m of the same height ~60%, 300+ m lower ~9%, the same lift
  // 6-14%, another sector 17-24%.
  const tops = new Map();
  for (const i of net.lifts) (tops.get(L[i].b) || tops.set(L[i].b, []).get(L[i].b)).push(i);
  let tot = 0, near = 0, lower = 0, same = 0, cross = 0;
  for (const [key, x] of r.report.dayPairs) {
    const j = r.report.targets[Math.floor(key / net.N)];
    const prev = tops.get(key % net.N);
    if (!prev) continue;
    const f = prev.reduce((a, i) => a + r.links.day[i], 0) || 1;
    for (const i of prev) {
      const w = (x * r.links.day[i]) / f;
      const dz = z[L[j].a] - z[L[i].a];
      tot += w;
      if (Math.abs(dz) < 150) near += w;
      if (dz <= -300) lower += w;
      if (i === j) same += w;
      if (net.sectorOf(L[i].lift) !== net.sectorOf(L[j].lift)) cross += w;
    }
  }
  const lifts = Object.values(r.lifts).filter((l) => !l.nursery);
  const longest = lifts.map((l) => [l.name, l.wait.day / 60]).sort((a, b) => b[1] - a[1]).slice(0, 3);
  const pct = (x) => Math.round((100 * x) / tot);
  out[d] = {
    secs: +secs.toFixed(1),
    next: { near: pct(near), lower: pct(lower), same: pct(same), sector: pct(cross) },
    notHome: { "16:30": +(1 - r.report.homeAt["16:30"]).toFixed(3), "17:00": +(1 - r.report.homeAt["17:00"]).toFixed(3) },
    queuingAtNoon: +(r.report.noon.queued / r.report.population).toFixed(3),
    longest: longest.map(([n, w]) => `${n} ${w.toFixed(1)}`),
    named: Object.fromEntries(names.map((n) => lifts.find((l) => l.name === n)).filter(Boolean).map((l) => [l.name,
      Object.fromEntries(["morning", "day", "evening"].map((v) => [v, `${l[v].toFixed(2)}x/${(l.wait[v] / 60).toFixed(1)}m`]))])),
  };
  const o = out[d];
  console.log(`\n${d} (${o.secs} s): next lift near ${o.next.near}% lower ${o.next.lower}% same ${o.next.same}% other sector ${o.next.sector}%;` +
    ` not home 16:30 ${(100 * o.notHome["16:30"]).toFixed(0)}%, 17:00 ${(100 * o.notHome["17:00"]).toFixed(0)}%;` +
    ` queuing at noon ${(100 * o.queuingAtNoon).toFixed(0)}%; longest day waits ${o.longest.join(", ")} min`);
  for (const [n, v] of Object.entries(o.named)) console.log(`  ${n.padEnd(18)} ${Object.entries(v).map(([k, x]) => `${k.slice(0, 3)} ${x}`).join("  ")}`);
}
const i = process.argv.indexOf("--json");
if (i > 0) writeFileSync(process.argv[i + 1], JSON.stringify({ params: JSON.parse(process.env.PARAMS || "{}"), out }, null, 1));

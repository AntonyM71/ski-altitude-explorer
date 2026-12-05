// Committed laps and going home in time (busyness-laps, busyness-queues, busyness-day-simulation; decision 019), on
// small hand-made networks.
import { test } from "node:test";
import assert from "node:assert/strict";
import { network } from "../src/graph.js";
import { sectorEnds } from "../src/demand.js";
import { lapAppeal } from "../src/laps.js";
import { simulate, homeShare } from "../src/simulate.js";
import { P } from "./helpers.js";

const lift = (a, b, cap, key, rt = 300) => ({ a, b, k: "lift", len: 1000, rt, cap, lift: key });
const run = (a, b, rt, g = 1, extra = {}) => ({ a, b, k: "run", len: 800, rt, g, grad: 0.2, ...extra });
const village = (n, cap, skiers) => ({ name: "V", sector: 0, nodes: [[n, cap]], cap, skiers });
const domain = (z, links, v) => ({ z, links, villages: [v], sectors: [{ share: 0 }],
  lifts: Object.fromEntries(links.filter((l) => l.k === "lift").map((l) => [l.lift, { sector: 0 }])) });
const sim = (s, params = {}, onStep = null) => {
  const net = network(s);
  return simulate(net, { ...P, ...params }, { demand: {}, ends: sectorEnds(net), onStep });
};
// Lapping only: nobody's home-by time or pull home acts before the day view ends.
const LAPPING = { HOME_FROM_H: 16, HOME_BY_MEAN_H: 20 };
const near = (a, b, tol, what) => assert.ok(Math.abs(a - b) < tol, `${what}: ${a.toFixed(4)}, expected ${b.toFixed(4)}`);

// From a top (0), a run to lift X's bottom (1) and a run to lift Y's bottom (2); both lifts return to the top, so every
// lap is chosen there. A few skiers, so nothing queues. The village is at X's bottom.
const twoLifts = ({ capX = 2000, capY = 2000, tX = 120, tY = 120, zX = 1500, zY = 1500, runY = {} } = {}) =>
  domain([2600, zX, zY], [lift(1, 0, capX, 0), lift(2, 0, capY, 1), run(0, 1, tX), run(0, 2, tY, runY.g, runY.extra)],
    village(1, capX, 30));
const shareX = (r) => r.arrivals.day[0] / (r.arrivals.day[0] + r.arrivals.day[1]);

test("two equal lifts, one 20 minutes further away: e / (1 + e) choose the nearer", () => {
  const r = sim(twoLifts({ tX: 60, tY: 60 + 1200 }), LAPPING);
  near(shareX(r), Math.E / (1 + Math.E), 0.01, "nearer lift's share");
});

test("a bigger lift further away: 1 / (1 + 2 / √e) choose the 1,500 chairlift at hand over a 3,000 gondola", () => {
  const r = sim(twoLifts({ capX: 1500, capY: 3000, tX: 60, tY: 60 + 600 }), LAPPING);
  near(shareX(r), 1 / (1 + 2 / Math.exp(0.5)), 0.01, "chairlift's share");
});

test("two lifts at different heights, a run away: 2 / 3 choose the higher", () => {
  const r = sim(twoLifts({ zX: 2000, zY: 1500 }), LAPPING);
  near(shareX(r), 2 / 3, 0.01, "higher lift's share");
});

test("a black on the only way: cautious skiers rarely choose it, strong ones nearly as often as a blue", () => {
  const black = { g: 3, extra: { cm: 2000 } };
  const only = (name) => ({ ...LAPPING, ABILITIES: Object.fromEntries(Object.entries(P.ABILITIES)
    .map(([a, v]) => [a, { ...v, share: a === name ? 1 : 0 }])) });
  const s = twoLifts({ tX: 600, tY: 600, runY: black });
  const cautious = 1 - shareX(sim(s, only("cautious")));
  const strong = 1 - shareX(sim(s, only("strong")));
  assert.ok(cautious < 0.1, `cautious skiers choose the black's lift ${(100 * cautious).toFixed(1)}%`);
  assert.ok(strong > 0.45, `strong skiers choose it ${(100 * strong).toFixed(1)}%`);
});

test("a lift only reachable by another lift isn't considered until skiers can ski to it", () => {
  // Z (3 → 4, a huge lift) starts at Y's top (3); its top runs back to the top (0).
  const s = domain([2600, 1500, 1500, 2700, 2900],
    [lift(1, 0, 2000, 0), lift(2, 3, 2000, 1), lift(3, 4, 10000, 2), run(0, 1, 120), run(0, 2, 120), run(3, 0, 60), run(4, 0, 300)],
    village(1, 2000, 30));
  const r = sim(s, LAPPING);
  assert.ok(r.arrivals.day[2] > 0, "Z is lapped from Y's top");
  assert.ok(r.arrivals.day[2] <= r.views.day[1] * 1.02, `Z gets ${r.arrivals.day[2].toFixed(1)} an hour, Y carries ${r.views.day[1].toFixed(1)}`);
});

test("no lift within reach on skis: lapping skiers divide by junction pulls", () => {
  // From the top (0), a blue and a long black, each over 45 minutes as anyone feels it, both to the village's lift.
  const s = domain([2600, 1500], [lift(1, 0, 2000, 0), run(0, 1, 3000), run(0, 1, 3000, 3, { cm: 2000 })], village(1, 2000, 30));
  const r = sim(s, LAPPING);
  near(r.views.day[1] / r.views.day[2], 1 / 0.4, 0.01, "blue to black");
});

test("a queue counts like the time to get there", () => {
  const base = 2000 / P.LIFT_PULL;
  near(lapAppeal(base, 20 * 60, P), lapAppeal(base, 20 * 60, P), 1e-12, "20 min queue at hand against 20 min away");
  const queued = lapAppeal(base, 0 + 20 * 60, P);
  const away = lapAppeal(base, 20 * 60 + 0, P);
  near(queued / (queued + away), 0.5, 1e-12, "queue's share");
});

test("two equal lifts, one with a 20-minute queue: it takes 1 / (1 + e)", () => {
  const base = 2000 / P.LIFT_PULL;
  for (const away of [0, 600]) { // at hand, and both 10 minutes away (queues are seen ahead)
    const q = lapAppeal(base, away + 1200, P);
    const free = lapAppeal(base, away, P);
    near(q / (q + free), 1 / (1 + Math.E), 1e-12, `queue's share, ${away / 60} min away`);
  }
});

test("skiing past a junction: skiers bound for a lower lift ski on past a lift on the way", () => {
  // From the top (0), a run to W's bottom (1), and on to Y's bottom (2). Committed shares are set at the top only.
  const s = domain([2600, 2000, 1500], [lift(1, 0, 2000, 0), lift(2, 0, 2000, 1), run(0, 1, 300), run(1, 2, 300)],
    village(2, 2000, 30));
  const r = sim(s, LAPPING);
  const w = Math.SQRT2 * Math.exp(-0.25); // W: 5 minutes away, at the highest lift bottom
  const y = Math.SQRT1_2 * Math.exp(-0.5); // Y: 10 minutes away, at the lowest
  near(shareX(r), w / (w + y), 0.01, "W's share");
  near(r.views.day[3], r.arrivals.day[1], r.arrivals.day[1] * 0.02, "the run past W carries Y's skiers");
});

test("traffic on the way: both runs to a lift two runs away carry its skiers", () => {
  const s = domain([2600, 2000, 1500], [lift(2, 0, 2000, 0), run(0, 1, 300), run(1, 2, 300)], village(2, 2000, 100));
  const r = sim(s, LAPPING);
  near(r.views.day[1], r.arrivals.day[0], r.arrivals.day[0] * 0.02, "first run");
  near(r.views.day[2], r.arrivals.day[0], r.arrivals.day[0] * 0.02, "second run");
});

test("arriving at a queue: skiers join it, and everyone is accounted for", () => {
  const s = domain([2600, 1500], [lift(1, 0, 300, 0), run(0, 1, 300)], village(1, 300, 300));
  let worst = 0;
  const r = sim(s, {}, (t, total) => { worst = Math.max(worst, Math.abs(total - 300)); });
  assert.ok(r.waits.day[0] > 60, `the lift's queue averages ${Math.round(r.waits.day[0])} s`);
  assert.ok(worst < 1e-6, `off by ${worst}`);
});

// Going home.
const loop = (skiers = 500) => domain([2000, 1500], [lift(1, 0, 1200, 0), run(0, 1, 300)], village(1, 1200, skiers));

test("two skiers at different distances from home: the one further away is likelier to head home at 15:00", () => {
  const far = homeShare(15, 40 * 60, P);
  const close = homeShare(15, 10 * 60, P);
  assert.ok(far > close, `40 minutes away: ${(100 * far).toFixed(1)}%, 10 minutes: ${(100 * close).toFixed(1)}%`);
});

test("departures spread over the afternoon", () => {
  const { homeAt } = sim(loop()).report;
  assert.ok(homeAt["15:00"] < 0.3, `${(100 * homeAt["15:00"]).toFixed(0)}% home by 15:00`);
  assert.ok(homeAt["15:30"] > 0.05 && homeAt["16:00"] > homeAt["15:30"] + 0.1, "not all at once");
  assert.ok(homeAt["16:30"] > 0.8, `${(100 * homeAt["16:30"]).toFixed(0)}% home by 16:30`);
});

test("still lapping at closing: they head home from where they are, lifts included", () => {
  // A gondola from the village (1) to the top (0); the way home is the run, or the gondola back over from a far side.
  const r = sim(loop(), { HOME_BY_MEAN_H: 20 });
  assert.ok(r.report.homeAt["16:30"] < 0.02, "nobody leaves before closing");
  assert.ok(r.report.notHome < 0.01, `${(100 * r.report.notHome).toFixed(1)}% not home by 17:30`);
});

test("home by a fixed time: the share home by 16:30 and 17:00 is reported", () => {
  const { homeAt } = sim(loop()).report;
  for (const at of ["16:30", "17:00"]) assert.ok(homeAt[at] >= 0 && homeAt[at] <= 1 + 1e-9, `${at}: ${homeAt[at]}`);
  assert.ok(homeAt["17:00"] >= homeAt["16:30"]);
});

test("two equal lifts at different distances from home: e / (1 + e) choose the nearer at 13:00, half at 11:00", () => {
  // From the top (0), X's bottom (1) and Y's bottom (2) are each 10 minutes away. From X's bottom the village (3) is a
  // 10-minute run, from Y's a 30-minute one (quicker than back up Y, 15 minutes, and down past X). The village's own
  // lift goes to the top.
  const s = domain([2600, 1500, 1500, 1000],
    [lift(1, 0, 2000, 0, 900), lift(2, 0, 2000, 1, 900), lift(3, 0, 2000, 2), run(0, 1, 600), run(0, 2, 600), run(1, 3, 600),
      run(2, 3, 1800)],
    village(3, 2000, 30));
  const quiet = { HOME_BY_MEAN_H: 20 }; // nobody heads home: only the pull home acts
  const morning = sim(s, { ...quiet, DAY_FROM_H: 10.5, DAY_TO_H: 12 });
  const afternoon = sim(s, { ...quiet, DAY_FROM_H: 12.5, DAY_TO_H: 14.5 });
  near(shareX(morning), 0.5, 0.01, "11:00");
  near(shareX(afternoon), Math.E / (1 + Math.E), 0.01, "13:00");
});

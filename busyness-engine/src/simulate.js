// The simulated day (busyness-day-simulation; docs/decisions/017, 019). Skiers are fractional flows, grouped into
// cohorts by home village and purpose (lapping, heading for a sector, heading home), stepped through the day STEP_S at
// a time. A lift boards only who is waiting at its bottom, up to its capacity; nobody comes off a lift's top unless
// they rode it. Lapping skiers commit to their next lift and ski there; from HOME_FROM_H each heads home once their
// home-by time comes within reach; lifts close at CLOSE_H. The views are averages over windows of the day.
import { routes } from "./graph.js";
import { lapAppeal, pulls } from "./laps.js";
import { routeTimes, noiseFactors } from "./routing.js";
import { gaussian } from "./random.js";

const EPS = 1e-9;

/**
 * Of the lapping skiers choosing their next lift at hour h, the share heading home now (busyness-day-simulation,
 * "Skiers head home in time"): those whose home-by time came within reach since their last choice, HOME_LAP_MIN ago,
 * out of those whose time hadn't. Within reach: h + homeS (the time home) + HOME_MARGIN_MIN. At the first choice
 * (first), everyone whose time is already within reach.
 */
export function homeShare(h, homeS, P, first = false) {
  const F = (x) => normalCdf((x - P.HOME_BY_MEAN_H) / P.HOME_BY_SD_H);
  const x = h + (homeS + P.HOME_MARGIN_MIN * 60) / 3600;
  if (x < P.HOME_BY_MEAN_H - 8 * P.HOME_BY_SD_H) return 0; // under 1e-15 of skiers: skip the arithmetic
  const before = first ? 0 : F(x - P.HOME_LAP_MIN / 60);
  return before < 1 ? Math.min(1, Math.max(0, (F(x) - before) / (1 - before))) : 1;
}

/** The normal distribution's cumulative share at z (Abramowitz and Stegun 7.1.26, to 1.5e-7). */
const normalCdf = (z) => {
  const x = Math.abs(z) / Math.SQRT2;
  const u = 1 / (1 + 0.3275911 * x);
  const erf = 1 - ((((1.061405429 * u - 1.453152027) * u + 1.421413741) * u - 0.284496736) * u + 0.254829592) * u * Math.exp(-x * x);
  return 0.5 * (1 + Math.sign(z) * erf);
};

/**
 * Simulate a domain's day.
 * @param {ReturnType<import("./graph.js").network>} net
 * @param {object} P
 * @param {{demand: Record<string, [number, number][]>, ends: {bottoms: Map<number, number>[]},
 *   onStep?: (t: number, total: number) => void}} opts  commuters per "ability|village" and destination sector
 *   (demand.js), each sector's lift bottoms, and (for tests) a check after each step given everyone accounted for
 * @returns {{views: Record<string, Float64Array>, commute: Record<string, Float64Array>,
 *   arrivals: Record<string, Float64Array>, waits: Record<string, Float64Array>, report: object}}  per link and per
 *   hour for each window (day, morning, evening): skiers entering a run or walk, or boarding a lift; the same for
 *   commuters and skiers heading home; skiers arriving at a lift; its average wait beyond loading, in seconds
 */
export function simulate(net, P, opts) {
  return drive(simulateSteps(net, P, opts), searchHere);
}

/**
 * The routes of one reroute: to each destination, per link, the share of routes that take it from its start, blended
 * over abilities (by share) and draws (evenly). Each draw's times are varied by the same random factors at every
 * reroute (noiseFor). The simulation yields these requests so that they can be answered in this thread or across
 * workers, split by destination (search-pool.js), with the same result.
 * @param {{net: object, P: object, dests: number[][], evening: boolean[], wait: Float64Array, laps: Float64Array}} req
 *   evening: per destination, whether its routes are at the evening pace (going home)
 * @returns {Float64Array[]}  per destination, per link
 */
export function searchHere({ net, P, dests, evening, wait, laps }) {
  const { N, L } = net;
  const used = dests.map(() => new Float64Array(L.length));
  for (const pace of [false, true]) {
    if (!evening.includes(pace)) continue;
    const all = timesFor(net, P, pace, laps, wait);
    let j = 0;
    for (let draw = 0; draw < P.DRAWS; draw++) {
      for (const { share } of Object.values(P.ABILITIES)) {
        const times = all[j++];
        dests.forEach((d, k) => {
          if (evening[k] !== pace) return;
          const { prev } = routes(net, d, times, true);
          for (let n = 0; n < N; n++) if (prev[n] >= 0) used[k][prev[n]] += share / P.DRAWS;
        });
      }
    }
  }
  return used;
}

/** The random factors for each draw and ability's route times, drawn once per network and pace from P.SEED. */
const noiseFor = (net, P, evening) => {
  net._noise ||= new Map();
  if (!net._noise.has(evening)) {
    const rnd = gaussian(P.SEED);
    net._noise.set(evening, Array.from({ length: P.DRAWS * Object.keys(P.ABILITIES).length }, () => noiseFactors(net, P, rnd, evening)));
  }
  return net._noise.get(evening);
};

/**
 * Each draw and ability's route times (routeTimes with noiseFor), kept per network and pace between reroutes. Only
 * lifts' times change with their waits, so while laps is unchanged only they are redone, as routeTimes does them.
 */
const timesFor = (net, P, evening, laps, wait) => {
  const { L } = net;
  net._times ||= new Map();
  const noise = noiseFor(net, P, evening);
  const kept = net._times.get(evening);
  if (kept && kept.laps.every((x, i) => x === laps[i])) {
    kept.all.forEach((times, j) => {
      for (const i of kept.lifts) times[i] = (L[i].rt + wait[i]) * noise[j][i];
    });
    return kept.all;
  }
  const all = [];
  for (let draw = 0; draw < P.DRAWS; draw++) {
    for (const [ability, { feel }] of Object.entries(P.ABILITIES)) {
      all.push(routeTimes(net, P, { feel, laps, noise: noise[all.length], ability, evening, wait }));
    }
  }
  const lifts = [];
  L.forEach((l, i) => { if (l.k === "lift") lifts.push(i); });
  net._times.set(evening, { laps: Float64Array.from(laps), all, lifts });
  return all;
};

/** Run a generator of route-search requests to its end, answering each with search. */
export function drive(gen, search) {
  for (let r = gen.next(); ; r = gen.next(search(r.value))) if (r.done) return r.value;
}

/** simulate, as a generator yielding its route searches (searchHere). */
export function* simulateSteps(net, P, { demand, ends, onStep = null }) {
  const { N, L, outs, structure } = net;
  const { villages, sectors } = structure;
  const V = villages.length;
  const S = sectors.length;
  const M = S + 2; // purposes: 0 lapping, 1 heading home, 2 + s heading for sector s
  const C = V * M;
  const step = P.STEP_S;
  const steps = Math.round(((P.EVENING_TO_H - P.START_H) * 3600) / step);
  const at = (h) => Math.round(((h - P.START_H) * 3600) / step); // the step at an hour of the day
  const homeStep = at(P.HOME_H);
  const homeFromStep = at(P.HOME_FROM_H);
  const closeStep = at(P.CLOSE_H);
  const windows = {
    morning: [0, at(P.MORNING_TO_H)],
    day: [at(P.DAY_FROM_H), at(P.DAY_TO_H)],
    evening: [homeStep, at(P.EVENING_VIEW_TO_H)],
  };
  const dayMid = Math.round((windows.day[0] + windows.day[1]) / 2);
  const carriers = []; // lifts, and rides down: they board from a queue at their start
  const isCarrier = new Uint8Array(L.length);
  L.forEach((l, i) => {
    if (l.k === "lift" || l.k === "download") {
      carriers.push(i);
      isCarrier[i] = 1;
    }
  });

  // Where skiers are: at junctions (pool), on their way along a link (ring, by the step they arrive), at a lift.
  let maxRt = 0;
  for (const l of L) maxRt = Math.max(maxRt, l.rt);
  const R = Math.ceil(maxRt / step) + 2;
  // ponytail: dense N × cohorts slots (tens of MB for the biggest domains); sparse slots if memory matters.
  const ring = Array.from({ length: R }, () => new Float64Array(N * C));
  const pool = new Float64Array(N * C);
  const queue = new Float64Array(L.length * C);
  const home = new Float64Array(V);

  /** Send amount of cohort c along link i (taking rt seconds) from junction n at step t. */
  // Per link: its end, and the whole steps (f) and the part of a step (late) it takes, for travel.
  const lb = Int32Array.from(L, (l) => l.b);
  const lf = Int32Array.from(L, (l) => Math.floor(l.rt / step));
  const late = Float64Array.from(L, (l) => l.rt / step - Math.floor(l.rt / step));
  const travel = (i, c, a, t, n) => {
    // split between the steps either side of the exact arrival, keeping the mean time
    const f = lf[i];
    const to = lb[i] * C + c;
    const early = a * (1 - late[i]);
    if (early > 0) {
      if (f === 0 && lb[i] > n) pool[to] += early; // lower down: reached later in this step's sweep
      else ring[(t + Math.max(f, 1)) % R][to] += early;
    }
    const later = a * late[i];
    if (later > 0) ring[(t + f + 1) % R][to] += later;
  };

  const wait = new Float64Array(L.length); // a lift's current wait beyond loading, seconds
  const queued = (i) => {
    let q = 0;
    for (let c = 0; c < C; c++) q += queue[i * C + c];
    return q;
  };
  const refreshWaits = () => {
    for (const i of carriers) wait[i] = (queued(i) / L[i].cap) * 3600;
  };

  // Committed laps (busyness-laps, "Lapping skiers choose their next lift"): at a junction, lapping skiers split over
  // the lifts they can reach on skis by appeal, capacity ÷ LIFT_PULL × altitude factor × e ^ (−(time there + wait) ÷
  // LAP_TAU_MIN), per ability group. Each share goes straight into an arrival ring (incoming, per lift and village) and
  // joins the queue when it arrives. Its run traffic is tallied per window and spread along the route when flushed.
  const MAXT = P.LAP_MAX_MIN * 60;
  const targets = net.lifts; // nursery lifts aren't lapped
  const T = targets.length;
  const bz = targets.map((i) => net.z[L[i].a]);
  const zlo = Math.min(...bz);
  const zspan = Math.max(...bz) - zlo || 1;
  const appeal0 = targets.map((i) => (L[i].cap / P.LIFT_PULL) * P.ALT_RATIO ** ((net.z[L[i].a] - zlo) / zspan - 0.5));
  const abil = Object.values(P.ABILITIES);
  const A = abil.length;
  const lapRoutes = Object.entries(P.ABILITIES).map(([ability, { feel }]) => { // runs and walks, as each group feels them
    const times = routeTimes(net, P, { feel, laps: new Float64Array(L.length), ability });
    for (let i = 0; i < L.length; i++) if (L[i].k === "lift" || L[i].k === "download") times[i] = Infinity;
    return targets.map((j) => routes(net, [L[j].a], times, true));
  });
  const R2 = Math.ceil((3 * MAXT) / step) + 3; // the physical time there, which can exceed the felt limit
  const incoming = Array.from({ length: R2 }, () => new Float64Array(T * V));
  const choiceCache = new Map();
  const BUCKETS = ["morning", "day", "evening", "half0", "half1"];
  let choiceGen = 0; // bumped whenever waits or times home refresh, so cached pull-home weights are redone
  /** A junction's lift shares, by appeal with each lift's current wait, normalised per ability group, then by its share. */
  const weigh = (c) => {
    const sums = new Float64Array(A);
    for (let e = 0; e < c.ks.length; e++) {
      c.w[e] = lapAppeal(appeal0[c.ks[e]], c.t[e] + wait[targets[c.ks[e]]], P); // a minute queueing counts as a minute there
      sums[c.as[e]] += c.w[e];
    }
    let shareTot = 0;
    for (let a = 0; a < A; a++) if (sums[a] > 0) shareTot += abil[a].share;
    for (let e = 0; e < c.ks.length; e++) c.w[e] = (abil[c.as[e]].share / shareTot) * (c.w[e] / sums[c.as[e]]);
  };
  /** The lifts on offer at junction n (cached): per ability group, the LAP_K most appealing within LAP_MAX_MIN. */
  const choicesAt = (n) => {
    if (choiceCache.has(n)) return choiceCache.get(n);
    const c = { ks: [], as: [], st: [], t: [] };
    for (let a = 0; a < A; a++) {
      const cand = [];
      for (let k = 0; k < T; k++) {
        const b = lapRoutes[a][k].best[n];
        if (b <= MAXT) cand.push([k, lapAppeal(appeal0[k], b, P), b]);
      }
      cand.sort((x, y) => y[1] - x[1]);
      for (const [k, , b] of cand.slice(0, P.LAP_K)) {
        let phys = 0;
        for (let m = n, g = 0; m !== L[targets[k]].a && g++ < N; ) {
          const i = lapRoutes[a][k].prev[m];
          phys += L[i].rt;
          m = L[i].b;
        }
        c.ks.push(k);
        c.as.push(a);
        c.st.push(Math.min(R2 - 1, Math.round(phys / step)));
        c.t.push(b);
      }
    }
    // dep: per bucket, the skiers who left here for each lift, until flushed into run traffic
    const out = c.ks.length ? { ...c, n, w: new Float64Array(c.ks.length), dep: BUCKETS.map(() => new Float64Array(c.ks.length)) } : null;
    if (out) weigh(out);
    choiceCache.set(n, out);
    return out;
  };

  /** Each junction's next links and their shares (hops(n): [link, share] pairs or null), flat: n's are start[n] to start[n + 1]. */
  const hopTable = (hops) => {
    const start = new Int32Array(N + 1);
    const link = [];
    const w = [];
    for (let n = 0; n < N; n++) {
      for (const [i, x] of hops(n) || []) {
        link.push(i);
        w.push(x);
      }
      start[n + 1] = link.length;
    }
    return { start, link: Int32Array.from(link), w: Float64Array.from(w) };
  };

  // Junction pulls, where no lift can be reached on skis (busyness-laps), refreshed every PULL_MIN with the lap choices.
  let lapHops = null;
  const refreshPulls = () => {
    const pull = pulls(net, P, wait, { altitude: true });
    lapHops = hopTable((n) => {
      let total = 0;
      const ways = outs[n].filter((i) => L[i].a !== L[i].b && pull[i] > 0); // runs looping within a station: none
      for (const i of ways) total += pull[i];
      return total > 0 ? ways.map((i) => [i, pull[i] / total]) : null;
    });
    for (const c of choiceCache.values()) if (c) weigh(c);
    choiceGen++;
  };

  // Routes: per destination, each junction's next links, blended over abilities (by share) and draws (evenly).
  const sectorDest = Array.from({ length: S }, (_, s) => [...ends.bottoms[s].keys()]);
  const villageDest = villages.map((v) => v.nodes.map(([n]) => n));
  const isSectorEnd = sectorDest.map((ns) => new Set(ns));
  const sectorEndsAt = Array.from({ length: N }, (_, n) => isSectorEnd.flatMap((e, s) => (e.has(n) ? [s] : [])));
  const homeAtN = new Uint8Array(V * N); // by village × junction: one of its stations
  villageDest.forEach((ns, vi) => ns.forEach((n) => { homeAtN[vi * N + n] = 1; }));
  const dayRate = new Float64Array(L.length); // runs' day traffic per hour, for skied-out runs on the way home
  let sectorHops = [];
  let homeHops = [];
  function* trees(dests, evening) {
    const used = yield { net, P, dests, evening, wait, laps: dayRate }; // searchHere
    return used.map((u) => hopTable((n) => outs[n].filter((i) => u[i] > 0).map((i) => [i, u[i]])));
  }

  // The time home from each junction, per village, at the evening pace with current waits, refreshed with the home
  // routes, for home-by times and the afternoon pull home.
  let homeTime = null;
  const refreshHomeTime = () => {
    const times = routeTimes(net, P, { feel: P.ABILITIES.intermediate.feel, laps: dayRate, ability: "intermediate",
      evening: true, wait });
    homeTime = villageDest.map((nodes) => routes(net, nodes, times, true).best);
    choiceGen++;
  };

  // Departures over ARRIVE_MIN from START_H: each station's share of its village is its lifts'.
  const departing = new Float64Array(N * C);
  const arriveSteps = Math.max(1, Math.round((P.ARRIVE_MIN * 60) / step));
  let population = 0;
  villages.forEach((v, vi) => {
    const locals = v.skiers * (1 - sectors[v.sector].share);
    const commuters = new Float64Array(S);
    for (const ability of Object.keys(P.ABILITIES)) {
      for (const [s, c] of demand[`${ability}|${vi}`] || []) commuters[s] += c;
    }
    for (const [n, stationCap] of v.nodes) {
      const part = v.cap > 0 ? stationCap / v.cap : 1 / v.nodes.length;
      departing[n * C + vi * M] += (locals * part) / arriveSteps;
      for (let s = 0; s < S; s++) departing[n * C + vi * M + 2 + s] += (commuters[s] * part) / arriveSteps;
    }
    population += locals + commuters.reduce((a, b) => a + b, 0);
  });

  // Accumulators, per window.
  const VIEWS = Object.keys(windows);
  const acc = Object.fromEntries(VIEWS.map((v) => [v, { flow: new Float64Array(L.length), commute: new Float64Array(L.length),
    arrive: new Float64Array(L.length), wait: new Float64Array(L.length) }]));
  const halves = [new Float64Array(L.length), new Float64Array(L.length)];
  const flow = new Float64Array(L.length);
  const commute = new Float64Array(L.length);
  const arrive = new Float64Array(L.length);
  let noon = null;
  const homeAt = {}; // share of the population home, every half hour from HOME_FROM_H

  // Lapping departures are tallied per bucket (BUCKETS: each view, and the day's two halves) on each junction's
  // choices, and spread along their routes into run traffic when flushed.
  const into = [acc.morning.flow, acc.day.flow, acc.evening.flow, halves[0], halves[1]];
  const span = [windows.morning, windows.day, windows.evening, [windows.day[0], dayMid], [dayMid, windows.day[1]]];
  const DAY = BUCKETS.indexOf("day");
  const dayPairs = new Map(); // by day: skiers leaving junction n for lift k (key k * N + n), for the KPI scripts
  const flush = () => {
    for (const lc of choiceCache.values()) {
      if (!lc) continue;
      lc.dep.forEach((dep, b) => {
        for (let e = 0; e < dep.length; e++) {
          const x = dep[e];
          if (x <= 0) continue;
          dep[e] = 0;
          const k = lc.ks[e];
          if (b === DAY) dayPairs.set(k * N + lc.n, (dayPairs.get(k * N + lc.n) || 0) + x);
          for (let m = lc.n, g = 0; m !== L[targets[k]].a && g++ < N; ) {
            const i = lapRoutes[lc.as[e]][k].prev[m];
            into[b][i] += x;
            m = L[i].b;
          }
        }
      });
    }
  };

  /** Lapping skiers (a, of village vi) at junction n with lifts on offer (lc) choose their next lift, or head home. */
  const lapOn = (lc, n, vi, a, t, open) => {
    let left = a;
    if (t >= homeFromStep && homeTime[vi][n] < Infinity) {
      const xh = a * homeShare(P.START_H + (t * step) / 3600, homeTime[vi][n], P, t === homeFromStep);
      if (xh > 0) {
        if (homeAtN[vi * N + n]) home[vi] += xh;
        else pool[n * C + vi * M + 1] += xh; // swept next, in this step
        left -= xh;
      }
    }
    // The afternoon pull home: a lift's appeal also falls with the time home from its bottom (cached per village).
    let w = lc.w;
    if (t >= homeFromStep) {
      lc.home ||= Array.from({ length: V }, () => ({ gen: -1, w: null, buf: new Float64Array(lc.ks.length) }));
      const h = lc.home[vi];
      if (h.gen !== choiceGen) {
        const hw = h.buf;
        let tot = 0;
        for (let e = 0; e < lc.ks.length; e++) {
          const th = homeTime[vi][L[targets[lc.ks[e]]].a];
          hw[e] = th < Infinity ? lapAppeal(lc.w[e], th, P) : 0;
          tot += hw[e];
        }
        if (tot > 0) for (let e = 0; e < hw.length; e++) hw[e] /= tot;
        h.gen = choiceGen;
        h.w = tot > 0 ? hw : null;
      }
      if (h.w) w = h.w;
    }
    for (let e = 0; e < lc.ks.length; e++) {
      const x = left * w[e];
      if (x <= 0) continue;
      const k = lc.ks[e];
      if (lc.st[e] <= 0) {
        queue[targets[k] * C + vi * M] += x;
        arrive[targets[k]] += x;
        continue;
      }
      incoming[(t + lc.st[e]) % R2][k * V + vi] += x;
      for (const b of open) lc.dep[b][e] += x;
    }
  };

  /** At CLOSE_H, everyone still out heads home; queued skiers stay only in the share whose way home is that lift. */
  const goHome = () => {
    const toHome = (arr, n0) => {
      for (let base = 0; base < arr.length; base += C) {
        for (let vi = 0; vi < V; vi++) {
          let moved = 0;
          for (let m = 0; m < M; m++) {
            if (m === 1) continue;
            moved += arr[base + vi * M + m];
            arr[base + vi * M + m] = 0;
          }
          arr[base + vi * M + 1] += moved;
          if (n0) n0(base / C, vi, moved);
        }
      }
    };
    for (const slot of incoming) { // ponytail: they turn for home from the lift they were heading to
      for (let k = 0; k < T; k++) {
        for (let vi = 0; vi < V; vi++) {
          const x = slot[k * V + vi];
          if (x > 0) pool[L[targets[k]].a * C + vi * M + 1] += x;
        }
      }
      slot.fill(0);
    }
    toHome(pool);
    for (const slot of ring) toHome(slot);
    toHome(queue, (i, vi, moved) => {
      if (moved <= 0) return;
      const hops = homeHops[vi];
      let stay = 0;
      if (hops) for (let h = hops.start[L[i].a]; h < hops.start[L[i].a + 1]; h++) if (hops.link[h] === i) stay += hops.w[h];
      const leave = moved * (1 - stay);
      queue[i * C + vi * M + 1] -= leave;
      pool[L[i].a * C + vi * M + 1] += leave;
    });
  };

  refreshWaits();
  refreshPulls();
  sectorHops = yield* trees(sectorDest, sectorDest.map(() => false));
  for (let t = 0; t < steps; t++) {
    if (t > 0 && t % Math.round((P.PULL_MIN * 60) / step) === 0) {
      flush();
      refreshWaits();
      refreshPulls();
    }
    const reroute = t > 0 && t % Math.round((P.REROUTE_MIN * 60) / step) === 0;
    const sectorNow = t < homeStep && reroute;
    const homeNow = t === homeFromStep || t === homeStep || (t > homeFromStep && reroute);
    if (t === homeStep) { // the day's run traffic, for skied-out runs on the way home
      flush();
      for (let i = 0; i < L.length; i++) dayRate[i] = acc.day.flow[i] / ((windows.day[1] - windows.day[0]) * step / 3600);
    }
    if (homeNow) refreshWaits();
    if (sectorNow || homeNow) { // both in one request, with the same waits
      const dests = [...(sectorNow ? sectorDest : []), ...(homeNow ? villageDest : [])];
      const hops = yield* trees(dests, dests.map((_, k) => !sectorNow || k >= S));
      if (sectorNow) sectorHops = hops.slice(0, S);
      if (homeNow) homeHops = hops.slice(sectorNow ? S : 0);
    }
    if (homeNow) refreshHomeTime();
    if (t === closeStep) goHome();

    // Arrivals due this step, and departures from the villages.
    const slot = ring[t % R];
    for (let k = 0; k < pool.length; k++) pool[k] += slot[k];
    slot.fill(0);
    if (t < arriveSteps) for (let k = 0; k < pool.length; k++) pool[k] += departing[k];
    flow.fill(0);
    commute.fill(0);
    arrive.fill(0);
    const due = incoming[t % R2]; // lapping skiers reaching their chosen lift join its queue
    for (let k = 0; k < T; k++) {
      for (let vi = 0; vi < V; vi++) {
        const x = due[k * V + vi];
        if (x <= 0) continue;
        queue[targets[k] * C + vi * M] += x;
        arrive[targets[k]] += x;
      }
    }
    due.fill(0);
    const open = [];
    span.forEach(([from, to], b) => { if (t >= from && t < to) open.push(b); });

    // The sweep: junctions highest first, so skiers pass down any chain of short links within the step.
    for (let n = 0; n < N; n++) {
      const base = n * C;
      const endsHere = sectorEndsAt[n];
      for (let vi = 0; vi < V; vi++) {
        const c0 = base + vi * M;
        for (const s of endsHere) {
          if (pool[c0 + 2 + s] > 0) { // commuters arrive, and lap from here
            pool[c0] += pool[c0 + 2 + s];
            pool[c0 + 2 + s] = 0;
          }
        }
        if (pool[c0 + 1] > 0 && homeAtN[vi * N + n]) {
          home[vi] += pool[c0 + 1];
          pool[c0 + 1] = 0;
        }
        for (let m = 0; m < M; m++) {
          const a = pool[c0 + m];
          if (a <= EPS) continue;
          const lc = m === 0 && t < closeStep ? choicesAt(n) : null;
          if (lc) {
            pool[c0] = 0;
            lapOn(lc, n, vi, a, t, open);
            continue;
          }
          const hops = m === 0 ? lapHops : m === 1 ? homeHops[vi] : sectorHops[m - 2];
          const h1 = hops ? hops.start[n + 1] : 0;
          let h = hops ? hops.start[n] : 0;
          if (h === h1) continue; // nowhere to go from here: they wait at the junction
          pool[c0 + m] = 0;
          const c = vi * M + m;
          for (; h < h1; h++) {
            const i = hops.link[h];
            const x = a * hops.w[h];
            if (isCarrier[i]) {
              queue[i * C + c] += x;
              arrive[i] += x;
            } else {
              flow[i] += x;
              if (m !== 0) commute[i] += x;
              travel(i, c, x, t, n);
            }
          }
        }
      }
    }

    // Lifts board from their queues, up to capacity, shared evenly across who is waiting.
    for (const i of carriers) {
      const q = queued(i);
      if (q <= EPS) {
        wait[i] = 0;
        continue;
      }
      const board = Math.min(q, (L[i].cap * step) / 3600);
      const r = board / q;
      for (let c = 0; c < C; c++) {
        const x = queue[i * C + c] * r;
        if (x <= 0) continue;
        queue[i * C + c] -= x;
        if (c % M !== 0) commute[i] += x;
        travel(i, c, x, t, Infinity);
      }
      flow[i] += board;
      wait[i] = ((q - board) / L[i].cap) * 3600; // sampled for the views; pulls and routes refresh on their own clock
    }

    for (const v of VIEWS) {
      const [from, to] = windows[v];
      if (t < from || t >= to) continue;
      const a = acc[v];
      for (let i = 0; i < L.length; i++) {
        a.flow[i] += flow[i];
        a.commute[i] += commute[i];
        a.arrive[i] += arrive[i];
        a.wait[i] += wait[i];
      }
      if (v === "day") {
        const h = halves[t < dayMid ? 0 : 1];
        for (let i = 0; i < L.length; i++) h[i] += flow[i];
      }
    }
    if (onStep) {
      let total = home.reduce((s, x) => s + x, 0);
      for (const arr of [pool, queue, ...ring, ...incoming]) for (const x of arr) total += x;
      if (t + 1 < arriveSteps) for (const x of departing) total += x * (arriveSteps - t - 1); // not yet set off
      onStep(t, total);
    }
    const h = P.START_H + ((t + 1) * step) / 3600;
    if (h >= P.HOME_FROM_H && ((t + 1) * step) % 1800 === 0) {
      const hh = Math.floor(h + 1e-9);
      homeAt[`${hh}:${String(Math.round((h - hh) * 60)).padStart(2, "0")}`] = home.reduce((s, x) => s + x, 0) / population;
    }
    if (t === at(12)) {
      const sum = (arr) => {
        let s = 0;
        for (let k = 0; k < arr.length; k++) s += arr[k];
        return s;
      };
      const byJunction = Array.from({ length: N }, (_, n) => [n, pool.subarray(n * C, (n + 1) * C).reduce((s, x) => s + x, 0)]);
      noon = { atJunctions: sum(pool), queued: sum(queue), moving: [...ring, ...incoming].reduce((s, r) => s + sum(r), 0),
        stuck: byJunction.filter(([, x]) => x > 1).sort((x, y) => y[1] - x[1]).slice(0, 25) };
    }
  }
  flush();

  // Per hour over each window; waits averaged over its steps.
  const views = {};
  const commuteViews = {};
  const arrivals = {};
  const waits = {};
  for (const v of VIEWS) {
    const n = windows[v][1] - windows[v][0];
    const hours = (n * step) / 3600;
    views[v] = acc[v].flow.map((x) => x / hours);
    arrivals[v] = acc[v].arrive.map((x) => x / hours);
    waits[v] = acc[v].wait.map((x) => x / n);
    commuteViews[v] = acc[v].commute.map((x) => x / hours);
  }
  const halfHours = ((windows.day[1] - windows.day[0]) * step) / 3600 / 2;
  const unsettled = [];
  for (let i = 0; i < L.length; i++) {
    const [a, b] = [halves[0][i] / halfHours, halves[1][i] / halfHours];
    const hi = Math.max(a, b);
    if (hi >= 100 && Math.abs(a - b) / hi > 0.1) unsettled.push({ link: i, first: a, second: b });
  }
  const sumHome = home.reduce((s, x) => s + x, 0);
  return {
    views, commute: commuteViews, arrivals, waits,
    report: { population, notHome: population > 0 ? 1 - sumHome / population : 0, homeAt, noon, unsettled, dayPairs, targets },
  };
}

// Route searches across workers, for runParallel (index.js). Each worker builds the domain's network once; a reroute's
// destinations are dealt out in turn, and each worker answers its own as simulate.js searchHere does, so the result
// is the same as in one thread. Works with browser Workers and Node's worker_threads.

/**
 * @param {object} structure  the domain's structure file
 * @param {object} P  the behaviour constants
 * @param {Array<Worker | import("node:worker_threads").Worker>} workers  each running search-worker.js
 * @returns {(req: {dests: number[][], evening: boolean[], wait: Float64Array, laps: Float64Array}) => Promise<Float64Array[]>}
 */
export function searchPool(structure, P, workers) {
  // One request in flight per worker: its resolve and reject.
  const pending = workers.map((w, i) => {
    const settle = (ok, x) => {
      const p = pending[i];
      pending[i] = null;
      if (p) p[ok ? 0 : 1](x);
    };
    const failed = (e) => settle(false, new Error(`route search worker failed: ${e.message}`));
    if (w.on) w.on("message", (x) => settle(true, x)).on("error", failed);
    else {
      w.addEventListener("message", (e) => settle(true, e.data));
      w.addEventListener("error", failed);
    }
    w.postMessage({ structure, P });
    return null;
  });
  const ask = (i, msg) => new Promise((resolve, reject) => {
    pending[i] = [resolve, reject];
    workers[i].postMessage(msg);
  });
  const n = workers.length;
  return async ({ dests, evening, wait, laps }) => {
    const mine = workers.map((_, i) => dests.map((_, k) => k).filter((k) => k % n === i));
    const parts = await Promise.all(mine.map((ks, i) => (ks.length
      ? ask(i, { dests: ks.map((k) => dests[k]), evening: ks.map((k) => evening[k]), wait, laps }) : [])));
    return dests.map((_, k) => parts[k % n][Math.floor(k / n)]);
  };
}

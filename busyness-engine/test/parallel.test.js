// Route searches across workers give the same result as in one thread (search-pool.js).
import { test } from "node:test";
import assert from "node:assert/strict";
import { Worker } from "node:worker_threads";
import { run, runParallel } from "../src/index.js";
import { searchPool } from "../src/search-pool.js";
import { P, domain } from "./helpers.js";

test("a run with route searches across workers matches a run in one thread", async () => {
  const s = domain("serre-chevalier");
  const workers = Array.from({ length: 3 }, () => new Worker(new URL("../src/search-worker.js", import.meta.url)));
  try {
    const [a, b] = [run(s, P), await runParallel(s, P, searchPool(s, P, workers))];
    for (const v of ["day", "morning", "evening"]) {
      assert.deepEqual(Array.from(b.links[v]), Array.from(a.links[v]), v);
      assert.deepEqual(Array.from(b.waits[v]), Array.from(a.waits[v]), `${v} waits`);
    }
  } finally {
    await Promise.all(workers.map((w) => w.terminate()));
  }
});

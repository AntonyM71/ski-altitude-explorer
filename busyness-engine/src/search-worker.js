// A route-search worker for search-pool.js: first {structure, P}, then {dests, evening, wait, laps}, answered as
// simulate.js searchHere does. A browser worker or a Node worker thread.
import { network } from "./graph.js";
import { searchHere } from "./simulate.js";

let net = null;
let P = null;
const answer = (msg, reply) => {
  if (msg.structure) {
    net = network(msg.structure);
    P = msg.P;
    return;
  }
  const used = searchHere({ net, P, ...msg });
  reply(used, used.map((u) => u.buffer));
};

if (typeof self !== "undefined" && typeof self.postMessage === "function") {
  self.onmessage = (e) => answer(e.data, (x, transfer) => self.postMessage(x, transfer));
} else {
  const { parentPort } = await import("node:worker_threads");
  parentPort.on("message", (m) => answer(m, (x, transfer) => parentPort.postMessage(x, transfer)));
}

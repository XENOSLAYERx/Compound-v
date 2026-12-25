// One clock for every crossing: cars and people read it, and the lamps on the masts near a player are changed to match.
import { BlockPermutation, system } from "@minecraft/server";
import { G, TD, TW, eastbound, tileAt } from "./plan.js";
import { attempt, overworld } from "./lib.js";
import { anchor, at, builtAt, local } from "./world.js";
const T = { green: 220, amber: 40 }, CYCLE = 2 * (T.green + T.amber);
export function light(axis) { const c = system.currentTick % CYCLE, k = axis === "a" ? c : (c + CYCLE / 2) % CYCLE; return k < T.green ? "g" : k < T.green + T.amber ? "y" : "r"; }
/** People cross the avenue while the street has green, and the other way round, but do not start on the last few seconds. */
export function canCross(over) { const c = system.currentTick % CYCLE, k = over === "s" ? c : (c + CYCLE / 2) % CYCLE; return k < T.green - 70; }
let shown = "";
function lamps() {
  if (!anchor()) return; const k = light("a") + light("s"), all = k !== shown || system.currentTick % 200 < 10; shown = k; if (!all) return; const dim = overworld(), seen = new Set();
  for (const p of dim.getPlayers()) {
    const l = local(p.location), [i, j] = tileAt(l.x + TW / 2, l.z + TD / 2);
    for (let a = i - 1; a <= i + 1; a++) for (let b = j - 1; b <= j + 1; b++) {
      const x = a * TW, z = b * TD, id = `${a},${b}`; if (seen.has(id) || Math.hypot(x + 12 - l.x, z + 8 - l.z) > 90 || !builtAt(x + 2, z + 2)) continue; seen.add(id); const e = eastbound(b);
      const set = (X, Z, s, d) => attempt(() => { const q = dim.getBlock(at(X, G + 7, Z)); if (q?.typeId.startsWith("hh:signal_")) q.setPermutation(BlockPermutation.resolve("hh:signal_" + s, { "minecraft:cardinal_direction": d })); });
      set(x + 8, z + 13, k[0], "north"); set(x + 15, z + 2, k[0], "south"); e ? set(x + 21, z + 9, k[1], "west") : set(x + 2, z + 6, k[1], "east");
    }
  }
}
export const initSignals = () => system.runInterval(() => attempt(lamps), 10);

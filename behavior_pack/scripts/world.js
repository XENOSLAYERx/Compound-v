// Builds the endless city one tile at a time around the players, and remembers where it has been. Also the laboratories.
import { BlockVolume, ItemStack, system, world } from "@minecraft/server";
import { CITY } from "./data/city.js";
import { FEET, G, TD, TW, city, cityOf, isCore, plan, tileAt } from "./plan.js";
import { alive, attempt, clamp, ding, give, later, overworld, quality, sound, title, v3 } from "./lib.js";

let A;                                                       // where city coordinate 0,0,0 sits in this world
const built = new Map(), ready = [], asked = [];              // built tiles, listeners, requested tiles (fast travel)
let job, lastLook = 0;
export const work = { placed: 0, slowest: 0, tiles: 0 };
export const anchor = () => A;
export const at = (x, y, z) => v3(A.x + x, A.y + y, A.z + z);
export const local = (l) => v3(l.x - A.x, l.y - A.y, l.z - A.z);
export const onTile = (fn) => ready.push(fn);
export const RANGE = { Low: 72, Medium: 112, High: 160 };     // blocks ahead of a player that the city is built

// ---- memory: one bit per tile, 16 x 16 tiles to a saved string ---------------------------------------------------
const page = (i, j) => { const k = `hh:t_${i >> 4}_${j >> 4}`; let b = built.get(k); if (!b) { b = new Set(attempt(() => String(world.getDynamicProperty(k) ?? "").split(",").filter(Boolean).map(Number), [])); built.set(k, b); } return [k, b]; };
export const isBuilt = (i, j) => !!A && page(i, j)[1].has((i & 15) + (j & 15) * 16);
function markBuilt(i, j) { const [k, b] = page(i, j); b.add((i & 15) + (j & 15) * 16); world.setDynamicProperty(k, [...b].join(",")); }
export const builtAt = (x, z) => isBuilt(...tileAt(x, z));

export function startCity(a) { A = a; world.setDynamicProperty("hh:anchor", JSON.stringify(a)); }
export function request(i, j, then) { if (isBuilt(i, j)) return then?.(); asked.push({ i, j, then }); }

function next() {
  if (asked.length) { const q = asked.shift(); return isBuilt(q.i, q.j) ? (q.then?.(), undefined) : q; }
  let best, score = 1e9;
  for (const p of overworld().getPlayers()) {
    const l = local(p.location), v = attempt(() => p.getVelocity(), v3(0, 0, 0)), R = RANGE[quality(p).name], x = l.x + clamp(v.x * 50, -60, 60), z = l.z + clamp(v.z * 50, -60, 60), [ci, cj] = tileAt(x, z);
    if (Math.abs(l.y - G) > 150) continue;
    for (let i = ci - 2; i <= ci + 2; i++) for (let j = cj - 3; j <= cj + 3; j++) {
      const dx = Math.max(i * TW - x, 0, x - (i + 1) * TW), dz = Math.max(j * TD - z, 0, z - (j + 1) * TD), d = Math.hypot(dx, dz);
      if (d < R && d < score && !isBuilt(i, j)) { best = { i, j }; score = d; }
    }
  }
  return best;
}
/** In a normal world the ground is levelled first. The ready-made world is flat water and skips this. */
function level(j) {
  const fills = [], p = j.plan, x0 = A.x + j.i * TW, z0 = A.z + j.j * TD, dim = overworld(), sea = p.kind === "river";
  for (let y = G + 1; y < G + 100; y += 12) for (let q = 0; q < 4; q++) fills.push([x0 + q * 30, A.y + y, z0, x0 + q * 30 + 29, A.y + y + 11, z0 + TD - 1, "minecraft:air"]);
  for (let q = 0; q < 4; q++) fills.push([x0 + q * 30, A.y, z0, x0 + q * 30 + 29, A.y + G - 2, z0 + TD - 1, sea ? "minecraft:water" : "minecraft:stone"], [x0 + q * 30, A.y + G - 1, z0, x0 + q * 30 + 29, A.y + G, z0 + TD - 1, sea ? "minecraft:air" : "minecraft:stone"]);
  return fills.map(([a, b, c, d, e, f, t]) => () => attempt(() => dim.fillBlocks(new BlockVolume(v3(a, b, c), v3(d, e, f)), t, { ignoreChunkBoundErrors: true })));
}
const AREA = "hh_build";
function begin(q) {
  const x = A.x + q.i * TW, z = A.z + q.j * TD, dim = overworld(), p = plan(q.i, q.j), M = world.tickingAreaManager;
  job = { ...q, plan: p, wait: true, steps: [], n: 0 };
  if (A.level) job.steps.push(...level(job));
  for (const [n, a, b, c] of p.parts) job.steps.push(() => world.structureManager.place("hh:p_" + n, dim, v3(x + a, A.y + b, z + c), { includeEntities: false }));
  const from = v3(x - 2, A.y, z - 2), to = v3(x + TW + 1, A.y + 1, z + TD + 1), mine = job;
  const open = () => { if (job === mine) mine.wait = false; };
  attempt(() => { if (M.hasTickingArea(AREA)) M.removeTickingArea(AREA); });
  M.createTickingArea(AREA, { dimension: dim, from, to }).then(open, () => { mine.retry = 40; });
  mine.since = system.currentTick;
}
function finish() {
  const { i, j, then } = job; markBuilt(i, j); work.tiles++; const p = job.plan; job = undefined;
  attempt(() => world.tickingAreaManager.removeTickingArea(AREA)); then?.();
  for (const fn of ready) attempt(() => fn(i, j, p));
}
function step() {
  if (!A) return;
  if (!job) { if (asked.length || system.currentTick - lastLook >= 10) { lastLook = system.currentTick; const q = next(); if (q) attempt(() => begin(q)); } return; }
  if (job.wait) { if (system.currentTick - job.since > 400) { const q = { i: job.i, j: job.j, then: job.then }; job = undefined; if (q.then) asked.push(q); } return; }
  const t0 = Date.now();                                      // a few milliseconds each tick, so building never freezes the game
  while (job.n < job.steps.length) {
    const s = Date.now();
    try { job.steps[job.n](); } catch (e) { job.fails = (job.fails ?? 0) + 1; if (job.fails > 60) { console.warn(`HOTHOUSE: tile ${job.i},${job.j} part ${job.n}: ${e}`); job.n++; job.fails = 0; } return; }
    work.slowest = Math.max(work.slowest, Date.now() - s); work.placed++; job.n++;
    if (Date.now() - t0 >= 8) return;
  }
  finish();
}
export const busy = () => job && { i: job.i, j: job.j, done: job.n, of: job.steps.length };

// ---- laboratories --------------------------------------------------------------------------------------------------
export function labs() { return attempt(() => JSON.parse(String(world.getDynamicProperty("hh:labs") ?? "[]")), []) ?? []; }
const saveLabs = (L) => world.setDynamicProperty("hh:labs", JSON.stringify(L));
export const inLab = (l) => labs().find((b) => l.x >= b.box[0] - 1 && l.x <= b.box[3] + 1 && l.z >= b.box[2] - 1 && l.z <= b.box[5] + 1 && l.y >= b.box[1] - 2 && l.y <= b.box[4] + 2);
function addLab(o, P, box) {
  const w = ([x, y, z]) => [o.x + x, o.y + y, o.z + z], L = labs(), lab = { name: L.length ? `Laboratory ${L.length + 1}` : "Laboratory", spawn: w(P.spawn), door: w(P.door), box: [...w(box.slice(0, 3)), ...w(box.slice(3))], cells: P.cells.map(w) };
  L.push(lab); saveLabs(L); return lab;
}
const cellsAt = (x, z) => [0, 1, 2, 3].map((i) => [x, FEET, z + i * 6]);
/** Three animals to start on, one in each of the first three cells. The fourth is for a guest. */
export function stock(lab) {
  if (!overworld().getBlock(v3(...lab.cells[0]))) return false;
  ["zombie", "wolf", "skeleton"].forEach((k, i) => attempt(() => { const [x, y, z] = lab.cells[i], e = overworld().spawnEntity("minecraft:" + k, v3(x, y, z)); e.nameTag = { zombie: "Specimen: Zombie", wolf: "Specimen: Wolf", skeleton: "Specimen: Skeleton" }[k]; e.addTag("hh_specimen");
    if (k === "skeleton") for (const t of [1, 10]) later(t, () => alive(e) && attempt(() => e.runCommand("replaceitem entity @s slot.weapon.mainhand 0 air"))); // or it shoots people through the bars
  }));
  return true;
}
/** The laboratory kit: clears a 44 x 34 plot in front of the player and sets the building on it, door towards them. */
export function unrollLab(p) {
  const K = CITY.lab, dim = p.dimension, l = p.location; if (dim.id !== "minecraft:overworld") return p.sendMessage("§cThe laboratory only stands in the Overworld.");
  const o = v3(Math.floor(l.x - K.door[0]), Math.floor(l.y) - FEET, Math.floor(l.z) + 2), w = K.size[0], d = K.size[2], T = "hh_lab"; title(p, "§6Unrolling the laboratory", "Step back from the door", 60); sound(dim, "city.shutter", l);
  const go = () => {
    for (let y = FEET; y < FEET + 16; y += 8) dim.fillBlocks(new BlockVolume(v3(o.x, o.y + y, o.z), v3(o.x + w - 1, o.y + y + 7, o.z + d - 1)), "minecraft:air", { ignoreChunkBoundErrors: true });
    dim.fillBlocks(new BlockVolume(v3(o.x, o.y + G - 3, o.z), v3(o.x + w - 1, o.y + G - 1, o.z + d - 1)), "minecraft:stone", { ignoreChunkBoundErrors: true });
    for (const [n, a, b, c] of K.parts) world.structureManager.place("hh:p_" + n, dim, v3(o.x + a, o.y + b, o.z + c), { includeEntities: false });
    addLab(o, { ...K, cells: cellsAt(7.5, 9.5) }, [2, FEET, 2, 41, FEET + 9, 31]); ding(p, "ui.title"); title(p, "§6Your laboratory", "Knock someone out, drag them in, and pick a sap", 80); attempt(() => world.tickingAreaManager.removeTickingArea(T));
  };
  world.tickingAreaManager.createTickingArea(T, { dimension: dim, from: o, to: v3(o.x + w, o.y + 1, o.z + d) }).then(() => { try { go(); } catch (e) { p.sendMessage("§cThe laboratory did not fit here. Try flatter ground."); console.warn("HOTHOUSE lab: " + e); give(p, "labkit"); } }, () => { p.sendMessage("§cThe game is still loading this area. Try again."); give(p, "labkit"); });
}
export function goTo(p, l, text) { attempt(() => { p.camera.fade({ fadeTime: { fadeInTime: 0.2, holdTime: 0.6, fadeOutTime: 0.5 } }); }); system.runTimeout(() => attempt(() => { p.teleport(l, { dimension: overworld() }); if (text) title(p, text[0], text[1], 50); }), 6); }
/** Fast travel: the destination is built first, then the player arrives. */
export function travel(p, I, J) {
  const c = city(I, J), [i, j] = c.tile; ding(p, "ui.select"); const land = () => { if (p.isValid) goTo(p, at(i * TW + 22.5, FEET, j * TD + 14.5), ["§6" + c.name, "Your laboratory is in the Casebook"]); };
  if (!isBuilt(i, j)) p.onScreenDisplay.setActionBar(`§6On the way to ${c.name}…`); request(i, j, land);
}
export const cityName = (p) => { const l = local(p.location), [i, j] = tileAt(l.x, l.z); return city(...cityOf(i, j)); };

export function initWorld() {
  A = attempt(() => JSON.parse(String(world.getDynamicProperty("hh:anchor") ?? "null")), null) ?? undefined;
  onTile((i, j) => { if (i !== 2 || j !== 3 || labs().some((l) => l.home)) return; const P = CITY.core.places; addLab(A, { spawn: P.lab_spawn, door: P.lab0, cells: P.lab_cells }, [P.lab_box[0], FEET, P.lab_box[1], P.lab_box[2], FEET + 9, P.lab_box[3]]); const L = labs(); L[L.length - 1].home = true; saveLabs(L); });
  system.runInterval(step, 1);
  // the first animals arrive when somebody first comes near a laboratory
  system.runInterval(() => attempt(() => { const L = labs(), near = L.find((l) => !l.stocked && overworld().getPlayers({ location: v3(...l.spawn), maxDistance: 40 }).length); if (near && stock(near)) { near.stocked = true; saveLabs(L); } }), 20);
}

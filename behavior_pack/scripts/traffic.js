// Moving traffic on the lane grid, parked cars at the kerb, and what happens when a player takes the wheel.
import { system, world } from "@minecraft/server";
import { CITY } from "./data/city.js";
import { FEET, G, TD, TW, eastbound, hash, plan, tileAt } from "./plan.js";
import { add, alive, attempt, clamp, ding, dist, dot, flat, fx, hurt, later, mid, norm, now, overworld, prefs, push, quality, shake, sound, sub, v3 } from "./lib.js";
import { anchor, at, builtAt, isBuilt, local } from "./world.js";
import { light } from "./signals.js";
import { HELD, act, knockout, person, rec } from "./people.js";

export const isCar = (e) => !!e && e.typeId.startsWith("hh:vehicle_");
/** half length, top speed as a movement value, siren */
export const CARS = { taxi: [2.6, 0.37], sedan: [2.6, 0.39], police: [2.7, 0.44, 1], suv: [2.6, 0.37], van: [3.4, 0.31], ambulance: [3.1, 0.38, 1], engine: [4.9, 0.33, 1], bus: [5.6, 0.29] };
const kind = (e) => e.typeId.slice(11), LIMIT = { Low: [3, 5], Medium: [5, 8], High: [8, 14] };
const prop = (e, k, v) => attempt(() => e.setProperty("hh:" + k, v));
/** Emergency vehicles, driven by events.js; ordinary traffic waits behind them. */
export const obstacles = new Set();
const cars = new Map(), parked = new Map(), drivers = new Map();

// ---- paths -----------------------------------------------------------------------------------------------------------
// leg = {axis, i, j, s, line}: driving along an avenue (axis a, s = +1 south) or a street (axis s, s = +1 east) up to crossing i,j
const SOUTH = [7, 10], NORTH = [17, 13.6], pick = (o) => o[Math.floor(Math.random() * o.length)];
const stopAt = (g) => (g.axis === "a" ? { x: g.i * TW + g.line, z: g.j * TD + (g.s > 0 ? -4 : 20) } : { x: g.i * TW + (g.s > 0 ? -4 : 28), z: g.j * TD + 8 });
const tileOf = (g) => (g.axis === "a" ? [g.i, g.s > 0 ? g.j - 1 : g.j] : [g.s > 0 ? g.i - 1 : g.i, g.j]);
function onward(g, big) {
  const o = [], st = eastbound(g.j) ? 1 : -1;
  if (g.axis === "a") { o.push({ ...g, j: g.j + g.s }, { ...g, j: g.j + g.s }); if (!big) o.push({ axis: "s", i: g.i + (st > 0 ? 1 : 0), j: g.j, s: st, line: 8 }); }
  else { o.push({ ...g, i: g.i + g.s }, { ...g, i: g.i + g.s }); if (!big) o.push({ axis: "a", i: g.i, j: g.j + 1, s: 1, line: SOUTH[0] }, { axis: "a", i: g.i, j: g.j, s: -1, line: NORTH[0] }); }
  const f = o.filter((n) => isBuilt(...tileOf(n))); return f.length ? pick(f) : undefined;
}
function route(c, from) { c.pts = [from]; c.len = [0]; c.at = 0; push2(c, stopAt(c.leg)); c.stop = c.len[c.len.length - 1]; }
function push2(c, p) { const l = c.pts[c.pts.length - 1]; c.len.push(c.len[c.len.length - 1] + Math.hypot(p.x - l.x, p.z - l.z)); c.pts.push(p); }
function extend(c) {
  const g = c.leg, n = onward(g, c.big); if (!n) return false; const a = stopAt(g);
  if (n.axis !== g.axis) {                                    // a curve through the crossing
    const m = g.axis === "a" ? { x: a.x, z: g.j * TD + 8 } : { x: n.i * TW + n.line, z: a.z }, b = n.axis === "s" ? { x: (n.s > 0 ? n.i - 1 : n.i) * TW + (n.s > 0 ? 27 : -3) + (n.s > 0 ? 0 : 0), z: m.z } : { x: m.x, z: (n.s > 0 ? n.j - 1 : n.j) * TD + (n.s > 0 ? 19 : -3) };
    if (n.axis === "s") b.x = g.i * TW + (n.s > 0 ? 27 : -3); if (n.axis === "a") b.z = g.j * TD + (n.s > 0 ? 19 : -3);
    for (let k = 1; k <= 8; k++) { const t = k / 8, u = 1 - t; push2(c, { x: u * u * a.x + 2 * u * t * m.x + t * t * b.x, z: u * u * a.z + 2 * u * t * m.z + t * t * b.z }); }
  }
  c.leg = n; push2(c, stopAt(n)); c.passed = c.stop; c.stop = c.len[c.len.length - 1]; while (c.pts.length > 14 && c.len[1] < c.at - 2) { c.pts.shift(); c.len.shift(); } return true;
}
function sample(c, s) { let k = 1; while (k < c.len.length - 1 && c.len[k] < s) k++; const a = c.pts[k - 1], b = c.pts[k], l = c.len[k] - c.len[k - 1] || 1, t = clamp((s - c.len[k - 1]) / l, 0, 1.2); return { x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, dx: (b.x - a.x) / l, dz: (b.z - a.z) / l }; }

// ---- driving by computer ---------------------------------------------------------------------------------------------
const BRAKE = 0.022;
function drive(c, bodies) {
  const e = c.e, l = local(e.location); if (c.at > c.stop - 14 && !c.next) c.next = true;
  const L = light(c.leg.axis), toStop = c.stop - c.at; let v = c.max;
  if (toStop < 30) { if (L === "g" || (L === "y" && toStop < 3)) { if (toStop < 6 && !extend(c)) return gone(c); } else v = Math.min(v, Math.sqrt(Math.max(0, 2 * BRAKE * (toStop - 0.4)))); if (toStop < 0.3 && L === "r") v = 0; }
  const p = sample(c, c.at), fx_ = p.dx, fz = p.dz; let blocked = false;
  for (const b of bodies) {
    if (b.id === e.id) continue; const x = b.x - l.x, z = b.z - l.z, f = x * fx_ + z * fz; if (f < 0.5 || f > 22) continue; const side = Math.abs(x * fz - z * fx_); if (side > (b.car ? 1.9 : 1.7)) continue;
    const gap = f - c.half - b.half - (b.car ? 1.6 : 1.2); if (b.car && c.patience > 160 && !b.player) continue; const w = Math.sqrt(Math.max(0, 2 * BRAKE * gap)); if (w < v) { v = w; blocked = true; if (b.player && w < 0.05 && now() - (c.honk ?? 0) > 90) { c.honk = now(); sound(e.dimension, "car.horn", e.location, 0.9 + (c.half % 1) * 0.2); } }
  }
  c.patience = blocked && c.v < 0.03 ? (c.patience ?? 0) + 1 : Math.max(0, (c.patience ?? 0) - 2);
  c.v += clamp(v - c.v, -0.05, 0.008); if (c.v < 0.004) c.v = 0; c.at += c.v;
  const q = sample(c, c.at), ex = q.x - l.x, ez = q.z - l.z, off = Math.hypot(ex, ez), n = e.getVelocity();
  if (off > 3) { c.lost = (c.lost ?? 0) + 1; if (c.lost > 40) return gone(c); } else c.lost = 0;
  const k = off > 1 ? 1 / off : 1; e.applyImpulse(v3(ex * k - n.x, 0, ez * k - n.z));
  const a = sample(c, c.at - 1.4), b = sample(c, c.at + 1.4), yaw = (Math.atan2(-(b.x - a.x), b.z - a.z) * 180) / Math.PI, dy = ((yaw - c.yaw + 540) % 360) - 180; if (Math.abs(dy) > 0.4) { c.yaw = yaw; e.setRotation({ x: 0, y: yaw }); }
  show(e, c, c.v, clamp(-dy * 6, -32, 32));
}
/** Only sends what changed enough to see. */
function show(e, c, v, steer) { const V = Math.round(v * 20) / 20, S = Math.round(steer / 4) * 4; if (V !== c.sv) { c.sv = V; prop(e, "speed", clamp(V, -1, 2)); } if (S !== c.ss) { c.ss = S; prop(e, "steer", S); } }
function gone(c) { cars.delete(c.e.id); attempt(() => c.e.remove()); }

// ---- population --------------------------------------------------------------------------------------------------------
/** @type {[string, number][]} */
const MIX = [["taxi", 28], ["sedan", 30], ["suv", 12], ["van", 9], ["bus", 7], ["police", 6], ["ambulance", 4], ["engine", 4]], roll = (r) => { let n = r * 100; for (const [k, w] of MIX) if ((n -= w) < 0) return k; return "sedan"; };
const yawOf = (g) => (g.axis === "a" ? (g.s > 0 ? 0 : 180) : g.s > 0 ? -90 : 90);
function spawnTraffic(p, l) {
  const [i, j] = tileAt(l.x, l.z), k = roll(Math.random()), big = k === "bus" || k === "engine", g = Math.random() < 0.68 || big ? { axis: "a", i: i + pick([0, 0, 1]), j: 0, s: pick([1, -1]) } : { axis: "s", i: 0, j: j + pick([0, 0, 1]), line: 8 };
  if (g.axis === "a") { g.line = (g.s > 0 ? SOUTH : NORTH)[big ? 0 : pick([0, 1])]; const z = l.z + pick([1, -1]) * (34 + Math.random() * 18), [, tj] = tileAt(0, z); g.j = g.s > 0 ? tj + 1 : tj; g.from = { x: g.i * TW + g.line, z: clamp(z, tj * TD + 22, tj * TD + TD - 12) }; }
  else { g.s = eastbound(g.j) ? 1 : -1; const x = l.x + pick([1, -1]) * (34 + Math.random() * 18), [ti] = tileAt(x, 0); g.i = g.s > 0 ? ti + 1 : ti; g.from = { x: clamp(x, ti * TW + 32, ti * TW + TW - 12), z: g.j * TD + 8 }; }
  const f = g.from, d = Math.hypot(f.x - l.x, f.z - l.z); if (d < 26 || d > 58 || !builtAt(f.x, f.z)) return; for (const c of cars.values()) if (alive(c.e) && dist(local(c.e.location), v3(f.x, FEET, f.z)) < 15) return;
  attempt(() => { const w = at(f.x, FEET, f.z); if (!p.dimension.getBlock(w)?.isAir) return; const e = p.dimension.spawnEntity("hh:vehicle_" + k, w, { initialRotation: yawOf(g) }), c = { e, half: CARS[k][0], leg: g, big, v: 0.2, max: CARS[k][1] * (0.95 + Math.random() * 0.2), yaw: yawOf(g) }; route(c, f); e.addTag("hh_auto"); prop(e, "npc", true); if (CARS[k][2] && Math.random() < 0.3) { prop(e, "siren", true); c.max *= 1.35; c.siren = true; } cars.set(e.id, c); });
  return true;
}
/** Parked cars stand in the same bays every time, so a street looks the same when the player comes back. */
function bays(l) {
  const [ti, tj] = tileAt(l.x, l.z), out = [];
  for (let i = ti - 1; i <= ti + 1; i++) for (let j = tj - 1; j <= tj + 1; j++) {
    if (!isBuilt(i, j)) continue; const X = i * TW, Z = j * TD, T = plan(i, j), add2 = (x, z, y, k, n) => { const d = Math.hypot(x - l.x, z - l.z); if (d < 46) out.push({ x, z, yaw: y, k, id: `${i},${j},${n}`, d }); }; let n = 0;
    for (let z = 24; z < 68; z += 7) for (const [x, y] of [[5.1, 0], [18.9, 180]]) { const h = hash(i, j, 100 + n++); if (h < 0.5) add2(X + x, Z + z + 0.5, y, small(h * 2), n); }
    for (let x = 32; x < 112; x += 7) for (const z of [4.1, 11.9]) { const h = hash(i, j, 200 + n++); if (h < 0.42 && T.kind !== "river") add2(X + x + 0.5, Z + z, eastbound(j) ? -90 : 90, small(h * 2.38), n); }
    const S = T.kind === "core" ? CITY.core.spots.filter((s) => tileAt(s[1], s[3])[0] === i && tileAt(s[1], s[3])[1] === j) : T.spots.map(([t, x, y, z, d]) => [t, x + X, y, z + Z, d]);
    for (const [t, x, , z, d] of S) if (t.startsWith("park")) add2(x, z, { n: 180, s: 0, e: -90, w: 90 }[d], t[4] ? t.slice(5) : small(hash(i, j, n)), "s" + n++);
  }
  return out;
}
const small = (h) => (h < 0.2 ? "taxi" : h < 0.7 ? "sedan" : h < 0.88 ? "suv" : h < 0.95 ? "van" : "police");
function clearBay(dim, b) { const c = local(at(b.x, FEET, b.z)), s = Math.abs(b.yaw) === 90; for (const k of [-2, 0, 2]) if (!dim.getBlock(at(c.x + (s ? k : 0), FEET, c.z + (s ? 0 : k)))?.isAir) return false; return true; }
function populate() {
  if (!anchor()) return; const dim = overworld(), players = dim.getPlayers(); if (!players.length) return;
  for (const e of dim.getEntities({ families: ["vehicle"] })) {
    if (e.getDynamicProperty("hh:own") || e.getComponent("minecraft:rideable")?.getRiders().length) continue; let d = 1e9; for (const p of players) d = Math.min(d, flat(p.location, e.location)); const known = cars.has(e.id) || parked.has(e.id); if (!known && !e.hasTag("hh_auto")) continue; if (!known || d > (cars.has(e.id) ? 72 : 60)) { cars.delete(e.id); parked.delete(e.id); e.remove(); }
  }
  for (const [id, b] of parked) if (!alive(b.e)) parked.delete(id); const taken = new Set([...parked.values()].map((b) => b.bay));
  for (const p of players) {
    const l = local(p.location); if (l.y < G - 3 || l.y > G + 70 || !builtAt(l.x, l.z)) continue; const [M, S] = LIMIT[quality(p).name];
    if ([...cars.values()].filter((c) => alive(c.e) && flat(c.e.location, p.location) < 72).length < M) for (let k = 0; k < 4; k++) if (spawnTraffic(p, l)) break;
    let n = [...parked.values()].filter((b) => alive(b.e) && flat(b.e.location, p.location) < 60).length;
    for (const b of bays(l).sort((a, c) => a.d - c.d)) { if (n >= S) break; if (taken.has(b.id) || stolen.has(b.id) || b.d < 9) continue; attempt(() => { if (!clearBay(dim, b)) return stolen.add(b.id); const e = dim.spawnEntity("hh:vehicle_" + b.k, at(b.x, FEET, b.z), { initialRotation: b.yaw }); e.addTag("hh_auto"); parked.set(e.id, { e, bay: b.id }); taken.add(b.id); n++; }); if (n % 3 === 0) break; }
  }
}
const stolen = new Set();                                     // bays whose car a player took, or that something else fills

// ---- a player at the wheel ---------------------------------------------------------------------------------------------
const thefts = []; export const onTheft = (fn) => thefts.push(fn);
const leaves = []; export const onLeave = (fn) => leaves.push(fn);
export const riding = (p) => { const e = attempt(() => p.getComponent("minecraft:riding")?.entityRidingOn); return isCar(e) ? e : undefined; };
function takeOver(p, e) {
  const c = cars.get(e.id), b = parked.get(e.id); if (c || b || e.hasTag("hh_emerg")) for (const f of thefts) attempt(() => f(p, e, !!c));
  if (c) { cars.delete(e.id); prop(e, "npc", false); attempt(() => { const s = add(e.location, norm(v3(-c.leg.s, 0, 1)), 2.4), d = person(e.dimension, s, { "hh:vehicle_police": 2, "hh:vehicle_ambulance": 0, "hh:vehicle_engine": 1, "hh:vehicle_van": 5 }[e.typeId]), r = rec(d); r.s = "flee"; r.fear = e.location; r.until = now() + 300; act(d, "flee"); }); }
  if (b) { stolen.add(b.bay); parked.delete(e.id); } e.removeTag("hh_auto"); attempt(() => e.setDynamicProperty("hh:own", now() + 1)); const mine = e.dimension.getEntities({ families: ["vehicle"] }).filter((q) => q.getDynamicProperty("hh:own")); if (mine.length > 8) attempt(() => mine.filter((q) => q.id !== e.id && !q.getComponent("minecraft:rideable")?.getRiders().length).sort((q, w) => Number(q.getDynamicProperty("hh:own")) - Number(w.getDynamicProperty("hh:own")))[0]?.remove());
  sound(e.dimension, "car.door", e.location); later(6, () => sound(e.dimension, "car.start", e.location));
}
function wheel(p, e) {
  let d = drivers.get(p.id); if (!d || d.e.id !== e.id) { d = { e, v: 0.06, t: 0, last: e.location, yaw: e.getRotation().y, big: 0 }; drivers.set(p.id, d); takeOver(p, e); }
  const K = CARS[kind(e)], m = p.inputInfo.getMovementVector(), top = d.siren ? K[1] * 1.15 : K[1]; let gas = Math.max(Math.abs(m.y), Math.abs(m.x) * 0.6); d.t++;
  if (gas <= 0.1 && d.was > 0.06 && d.was > d.v * 1.2) gas = 1;        // moving under power although no stick value was reported
  d.v = gas > 0.1 ? Math.min(top, d.v + (top - d.v) * 0.035 + 0.0015) : Math.max(0.06, d.v * 0.9); if (Math.abs(d.v - (d.sent ?? 0)) > 0.008) { d.sent = d.v; attempt(() => e.getComponent("minecraft:movement").setCurrentValue(d.v)); }
  const l = e.location, mx = l.x - d.last.x, mz = l.z - d.last.z, r = e.getRotation().y, f = { x: -Math.sin((r * Math.PI) / 180), z: Math.cos((r * Math.PI) / 180) }, along = mx * f.x + mz * f.z, dy = ((r - d.yaw + 540) % 360) - 180; d.last = l; d.yaw = r;
  const v = Math.abs(along) < 3 ? along : 0; show(e, d, v, clamp(-dy * 5, -34, 34));
  if (d.was > 0.42 && v < d.was * 0.35 && gas > 0.1) { sound(e.dimension, "car.crash", l, 1, 0.8); shake(e.dimension, l, 0.5, 0.3, 6); fx(e.dimension, "might_rocks", add(add(l, v3(f.x, 0, f.z), K[0]), v3(0, 1, 0)), { rad: 0.8 }, true); d.v = 0.08; }
  if (Math.abs(dy) > 9 && v > 0.45 && d.t - (d.skid ?? -20) > 12) { d.skid = d.t; sound(e.dimension, "car.skid", l, 1, 0.5); fx(e.dimension, "skid", add(l, v3(f.x, 0, f.z), -K[0] * 0.7), {}, true); } d.was = d.was === undefined ? v : d.was * 0.5 + v * 0.5;
  if (d.t % 16 === 0) { sound(e.dimension, "car.engine", l, 0.62 + clamp(Math.abs(v), 0, 1) * 0.95, 0.32); fx(e.dimension, "exhaust", add(l, v3(f.x * -K[0], 0.35, f.z * -K[0])), { dx: -f.x, dy: 0.1, dz: -f.z }, true); }
  if (d.siren && d.t % 70 === 1) sound(e.dimension, "city.siren", l, 1, 0.7);
  const jump = attempt(() => p.inputInfo.getButtonState("Jump")) === "Pressed"; if (jump && !d.jump) { if (K[2]) { d.siren = !d.siren; prop(e, "siren", d.siren); if (d.siren) d.t = 0; } else sound(e.dimension, "car.horn", l); } d.jump = jump;
  if (d.t % 5 === 0 && prefs(p).hud) p.onScreenDisplay.setActionBar(`§l${Math.round(Math.abs(v) * 72)}§r km/h   §7${K[2] ? "Jump: siren" : "Jump: horn"}`);
  if (v > 0.22) {                                             // anyone in front of the bumper
    const n = add(l, v3(f.x, 0, f.z), K[0]); for (const q of e.dimension.getEntities({ location: n, maxDistance: 1.9, excludeFamilies: ["vehicle", "hh_fx", "inanimate"] })) {
      if (q.id === p.id || riding(q) || attempt(() => q.getComponent("minecraft:riding")) || (d.hit?.[q.id] ?? -99) > d.t - 30) continue; (d.hit ??= {})[q.id] = d.t; const out = v3(f.x, 0, f.z);
      if (q.typeId === "hh:citizen") { if (HELD.has(rec(q).s)) continue; knockout(q, p); push(q, out, 1 + v * 2, 0.35); } else { hurt(q, 4 + v * 14, p, "car"); push(q, out, 1 + v * 2, 0.35); } sound(e.dimension, "captive.punch", n, 0.7); shake(e.dimension, n, 0.3, 0.2, 6);
    }
  }
}
function tick() {
  if (!anchor()) return; const dim = overworld(), bodies = [];
  for (const [id, c] of cars) { if (!alive(c.e)) { cars.delete(id); continue; } const l = local(c.e.location); bodies.push({ id, x: l.x, z: l.z, half: c.half, car: true }); }
  for (const c of obstacles) if (alive(c.e)) { const l = local(c.e.location); bodies.push({ id: c.e.id, x: l.x, z: l.z, half: 3, car: true }); }
  for (const b of parked.values()) if (alive(b.e) && cars.size) { const l = local(b.e.location); bodies.push({ id: b.e.id, x: l.x, z: l.z, half: 2.6, car: true }); }
  for (const p of world.getAllPlayers()) { const e = riding(p); if (e) { const first = e.getComponent("minecraft:rideable").getRiders()[0]; if (first?.id === p.id) attempt(() => wheel(p, e)); const l = local(e.location); bodies.push({ id: e.id, x: l.x, z: l.z, half: 2.6, car: true, player: true }); } else { const d = drivers.get(p.id); if (d) { drivers.delete(p.id); if (alive(d.e)) { show(d.e, d, 0, 0); attempt(() => d.e.getComponent("minecraft:movement").setCurrentValue(0.12)); sound(d.e.dimension, "car.door", d.e.location); for (const f of leaves) attempt(() => f(p, d.e)); } } if (p.dimension.id === dim.id) { const l = local(p.location); bodies.push({ id: p.id, x: l.x, z: l.z, half: 0.3, player: true }); } } }
  if (cars.size) for (const e of dim.getEntities({ families: ["citizen"] })) { const l = local(e.location), u = ((l.x % TW) + TW) % TW, w = ((l.z % TD) + TD) % TD; if ((u > 3 && u < 21) || (w > 3 && w < 13)) bodies.push({ id: e.id, x: l.x, z: l.z, half: 0.3 }); }
  for (const c of [...cars.values()]) attempt(() => { drive(c, bodies); if (c.siren && now() % 80 === 0) sound(dim, "city.siren", c.e.location, 1, 0.6); });
}
export function initTraffic() {
  world.afterEvents.entityRemove.subscribe(({ removedEntityId: id }) => { cars.delete(id); parked.delete(id); });
  world.afterEvents.playerLeave.subscribe(({ playerId }) => drivers.delete(playerId));
  system.runInterval(tick, 1); system.runInterval(() => attempt(populate), 20);
}
export const count = () => ({ moving: cars.size, parked: parked.size });

// The people of the city: they walk the pavements, wait at crossings, stand behind counters, and can be knocked out.
import { system, world } from "@minecraft/server";
import { CITY } from "./data/city.js";
import { FEET, G, plan, tileAt } from "./plan.js";
import { add, alive, attempt, clear, dist, dot, flat, fx, later, mid, norm, now, onHit, overworld, pick, pose, push, quality, sound, sub, v3, yawTo } from "./lib.js";
import { anchor, at, builtAt, inLab, isBuilt, local } from "./world.js";
import { canCross } from "./signals.js";

export const folk = new Map();                                // entity id -> what this person is doing
export const JOBS = ["Paramedic", "Firefighter", "Police officer", "Reporter", "Cook", "Courier", "Builder", "Clerk"];
export const HELD = new Set(["out", "drag", "table", "change", "ride"]);
export const act = (e, a) => attempt(() => e.setProperty("hh:act", a));
export const jobOf = (e) => Number(attempt(() => e.getProperty("hh:job"), 0) ?? 0);
/** Every citizen is made here, so the job sticks. Ones from a spawn egg get theirs when they are first noticed. */
export function person(dim, l, job = Math.floor(Math.random() * 8)) { const e = dim.spawnEntity("hh:citizen", l); e.setProperty("hh:job", job); e.addTag("hh_job"); return e; }
export const rec = (e) => { let r = folk.get(e.id); if (!r) { r = { e, s: "walk", t: 0, daze: 0 }; folk.set(e.id, r); } return r; };
export function set(e, s, ticks = 0) { const r = rec(e); r.s = s; r.until = ticks ? now() + ticks : 0; r.leg = undefined; const low = HELD.has(s) && s !== "ride"; if (r.low !== low) { r.low = low; attempt(() => e.triggerEvent(low ? "hh:lie" : "hh:rise")); } attempt(() => e.setDynamicProperty("hh:held", HELD.has(s) || s === "captive" ? s : undefined)); return r; }

// ---- pavement grid: two lines beside every avenue and every street ------------------------------------------------
const X = (n) => (n >> 1) * 120 + (n & 1 ? 22.5 : 1.5), Z = (n) => (n >> 1) * 76 + (n & 1 ? 14.5 : 1.5);
const nearest = (f, v, unit) => { const b = Math.floor(v / unit) * 2; let best = b; for (let k = b - 1; k <= b + 2; k++) if (Math.abs(f(k) - v) < Math.abs(f(best) - v)) best = k; return best; };
const crossing = (r, a, b) => (a.z === b.z ? !(Math.min(a.x, b.x) & 1) && "a" : !(Math.min(a.z, b.z) & 1) && "s");
function choose(r) {
  const h = r.to, o = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => ({ x: h.x + a, z: h.z + b })).filter((n) => !(r.from && n.x === r.from.x && n.z === r.from.z) && builtAt((X(n.x) + X(h.x)) / 2, (Z(n.z) + Z(h.z)) / 2) && builtAt(X(n.x), Z(n.z)));
  return o.length ? pick(o) : r.from ?? { x: h.x, z: h.z ^ 1 };
}
function move(e, dx, dz, speed) { const v = e.getVelocity(), l = Math.hypot(dx, dz) || 1; e.applyImpulse(v3((dx / l) * speed - v.x, 0, (dz / l) * speed - v.z)); }
function face(r, yaw) { let d = ((yaw - (r.yaw ?? yaw) + 540) % 360) - 180; r.yaw = (r.yaw ?? yaw) + (Math.abs(d) < 20 ? d : Math.sign(d) * 20); if (Math.abs(d) > 1 || r.turn !== yaw) attempt(() => r.e.setRotation({ x: 0, y: r.yaw })); r.turn = yaw; }

const WALK = 0.105, RUN = 0.27;
function walk(r, l) {
  if (!r.to) { const x = nearest(X, l.x, 120), z = nearest(Z, l.z, 76); if (Math.abs(X(x) - l.x) < Math.abs(Z(z) - l.z)) { r.from = { x, z: z ^ 1 }; r.to = { x, z }; } else { r.from = { x: x ^ 1, z }; r.to = { x, z }; } }
  if (r.wait > now()) { if (r.look) face(r, r.look); return; }
  const tx = X(r.to.x), tz = Z(r.to.z), dx = tx - l.x, dz = tz - l.z, d = Math.hypot(dx, dz);
  if (d < 0.5) {
    const n = choose(r), c = crossing(r, r.to, n);
    if (c && !canCross(c)) { r.look = yawTo({ x: tx, z: tz }, { x: X(n.x), z: Z(n.z) }); r.wait = now() + 10; r.n = n; if (r.act !== "move") act(r.e, (r.act = "move")); return; }
    r.from = r.to; r.to = n; r.n = undefined;
    if (!c && Math.random() < 0.16) { r.wait = now() + 60 + Math.random() * 120; r.look = r.yaw + (Math.random() * 120 - 60); }
    return;
  }
  face(r, (Math.atan2(-dx, dz) * 180) / Math.PI); move(r.e, dx, dz, r.pace ?? (r.pace = WALK * (0.85 + Math.random() * 0.35)));
  if (r.t % 30 === 0) { if (r.lx !== undefined && Math.hypot(l.x - r.lx, l.z - r.lz) < 0.4) { r.stuck = (r.stuck ?? 0) + 1; if (r.stuck === 2) [r.from, r.to] = [r.to, r.from]; if (r.stuck > 5) return remove(r.e); } else r.stuck = 0; r.lx = l.x; r.lz = l.z; }
}
function flee(r, l) {
  const f = r.fear; if (!f || now() > r.until) { r.to = undefined; r.s = "walk"; act(r.e, (r.act = "move")); return; }
  const w = local(f), dx = l.x - w.x, dz = l.z - w.z, d = Math.hypot(dx, dz); if (d > 26) return void act(r.e, "cower");
  // run along the pavement line, away from the danger
  const alongX = Math.abs(l.x - X(nearest(X, l.x, 120))) > Math.abs(l.z - Z(nearest(Z, l.z, 76))), vx = alongX ? Math.sign(dx || 1) : (X(nearest(X, l.x, 120)) - l.x) * 0.4, vz = alongX ? (Z(nearest(Z, l.z, 76)) - l.z) * 0.4 : Math.sign(dz || 1);
  face(r, (Math.atan2(-vx, vz) * 180) / Math.PI); move(r.e, vx, vz, RUN);
}
export function remove(e) { folk.delete(e.id); attempt(() => e.remove()); }

// ---- being hurt ----------------------------------------------------------------------------------------------------
const outcomes = [];                                          // captive.js listens for knock-outs
export const onKnockout = (fn) => outcomes.push(fn);
export function knockout(e, by, ticks = 1800) {
  const r = rec(e); if (HELD.has(r.s)) return; set(e, "out", ticks); r.daze = 0; r.act = "out"; act(e, "out"); pose(e, "npc.ko", { blendOutTime: 0.05 }); fx(e.dimension, "knock", mid(e, 1.7)); sound(e.dimension, "captive.out", e.location); for (const f of outcomes) attempt(() => f(e, by));
}
/** Everyone who can see it runs. Police come closer. */
export function alarm(where, by, r = 16) {
  for (const o of overworld().getEntities({ type: "hh:citizen", location: where, maxDistance: r })) {
    const q = rec(o); if (HELD.has(q.s) || q.s === "captive" || !clear(o.dimension, mid(o, 1.6), add(where, v3(0, 1.2, 0)))) continue; fx(o.dimension, "alarm", mid(o, 2.3));
    if (jobOf(o) === 2 && by) { q.s = "chase"; q.by = by; q.until = now() + 500; act(o, "move"); } else { q.s = "flee"; q.fear = where; q.until = now() + 240 + Math.random() * 100; act(o, "flee"); }
  }
}
function struck(e, by, power = 1) {
  if (!alive(e)) return; const r = rec(e); if (HELD.has(r.s)) return; const d = by ? sub(e.location, by.location) : v3(0, 0, 0), behind = by && dot(norm(v3(d.x, 0, d.z)), norm(e.getViewDirection())) > 0.45;
  r.daze = now() - (r.hitAt ?? 0) > 160 ? 0 : r.daze; r.hitAt = now(); r.daze += power + (behind ? 2 : 0); sound(e.dimension, "captive.punch", e.location, 0.9 + Math.random() * 0.2); pose(e, "npc.hurt"); fx(e.dimension, "pile_jab", mid(e, 1.5)); push(e, d, 0.5, 0.16);
  if (r.daze >= 3) knockout(e, by); else { r.s = "flee"; r.fear = by?.location ?? e.location; r.until = now() + 200; act(e, "flee"); }
  if (by) alarm(e.location, by);
}
const chases = []; export const onCaught = (fn) => chases.push(fn);
function chase(r, l) {
  const p = r.by; if (!alive(p) || now() > r.until) { r.s = "walk"; r.to = undefined; return; } const w = local(p.location), dx = w.x - l.x, dz = w.z - l.z, d = Math.hypot(dx, dz); face(r, (Math.atan2(-dx, dz) * 180) / Math.PI);
  if (d > 40) { r.until = 0; return; } if (d > 1.7) return move(r.e, dx, dz, RUN * 0.92);
  pose(r.e, "npc.punch"); push(p, v3(dx, 0, dz), 0.7, 0.25); sound(r.e.dimension, "captive.punch", r.e.location, 1.1); r.until = now() + 60; for (const f of chases) attempt(() => f(r.e, p)); r.s = "walk"; r.to = undefined;
}

// ---- population ------------------------------------------------------------------------------------------------------
const keepers = new Map();
function populate() {
  if (!anchor()) return; const dim = overworld(), players = dim.getPlayers(); if (!players.length) return;
  const all = dim.getEntities({ type: "hh:citizen" });
  for (const e of all) {
    if (!e.hasTag("hh_job")) { e.addTag("hh_job"); if (!jobOf(e)) e.setProperty("hh:job", Math.floor(Math.random() * 8)); }
    const r = folk.get(e.id); if (!r) { const h = e.getDynamicProperty("hh:held"); if (h) { const q = set(e, h === "captive" ? "captive" : h === "table" ? "table" : "out", h === "captive" || h === "table" ? 0 : 900); act(e, q.s === "captive" ? "cower" : q.s); } else rec(e); continue; }
    if (HELD.has(r.s) || r.s === "captive") continue; let d = 1e9; for (const p of players) d = Math.min(d, dist(p.location, e.location)); if (d > (r.s === "keep" ? 44 : 60)) remove(e);
  }
  const street = [...folk.values()].filter((r) => alive(r.e) && ["walk", "flee", "chase"].includes(r.s));
  for (const p of players) {
    const l = local(p.location); if (l.y < G - 3 || l.y > G + 60 || !builtAt(l.x, l.z)) continue; const want = quality(p).people, have = street.filter((r) => flat(r.e.location, p.location) < 60).length;
    for (let n = have; n < Math.min(want, have + 3); n++) spawnWalker(p, l);
    shopkeepers(p, l);
  }
}
function spawnWalker(p, l) {
  const a = Math.random() * Math.PI * 2, d = 20 + Math.random() * 24; let x = l.x + Math.cos(a) * d, z = l.z + Math.sin(a) * d; const nx = nearest(X, x, 120), nz = nearest(Z, z, 76);
  if (Math.abs(X(nx) - x) < Math.abs(Z(nz) - z)) x = X(nx); else z = Z(nz); if (!builtAt(x, z)) return;
  const w = at(x, FEET, z), v = p.getViewDirection(), to = norm(sub(w, p.location)); if (d < 32 && dot(v, to) > 0.55 && clear(p.dimension, p.getHeadLocation(), add(w, v3(0, 1, 0)))) return;   // nobody appears in plain view
  attempt(() => { const b = p.dimension.getBlock(w); if (!b?.isAir) return; const e = person(p.dimension, w); rec(e).s = "walk"; });
}
function shopkeepers(p, l) {
  const [ti, tj] = tileAt(l.x, l.z);
  for (let i = ti - 1; i <= ti + 1; i++) for (let j = tj - 1; j <= tj + 1; j++) {
    if (!isBuilt(i, j)) continue; const T = plan(i, j), list = T.kind === "core" ? (i === ti && j === tj ? CITY.core.keep : []) : T.keep;
    for (const [job, x, y, z, d] of list) {
      const wx = T.kind === "core" ? x : x + i * 120, wz = T.kind === "core" ? z : z + j * 76, k = `${wx},${wz}`; if (Math.hypot(wx - l.x, wz - l.z) > 26) continue; const e = keepers.get(k); if (e && alive(e)) continue; const q = keepers.get(k + "t") ?? 0; if (q > now()) continue; keepers.set(k + "t", now() + 1200);
      attempt(() => { const n = person(p.dimension, at(wx, y, wz), job); const r = rec(n); r.s = "keep"; r.yaw = { n: 180, s: 0, e: -90, w: 90 }[d] ?? 0; n.setRotation({ x: 0, y: r.yaw }); act(n, "work"); keepers.set(k, n); });
    }
  }
}
function tick() {
  if (!anchor()) return;
  for (const [id, r] of folk) {
    if (!alive(r.e)) { folk.delete(id); continue; } r.t++;
    try {
      const l = local(r.e.location); if (l.y < G - 9) { remove(r.e); continue; }
      if (r.s === "walk") walk(r, l); else if (r.s === "flee") flee(r, l); else if (r.s === "chase") chase(r, l);
      else if (r.s === "out") { if (r.t % 24 === 0) fx(r.e.dimension, "daze", mid(r.e, 0.7)); if (r.until && now() > r.until) wake(r.e); }
      else if (r.s === "captive" && r.t % 100 === 0 && !inLab(r.e.location)) { r.s = "flee"; r.fear = r.e.location; r.until = now() + 300; attempt(() => r.e.setDynamicProperty("hh:held", undefined)); act(r.e, "flee"); }
    } catch { /* unloaded this tick */ }
  }
}
export function wake(e) {
  if (!alive(e)) return; if (inLab(e.location)) { const r = set(e, "captive"); r.act = "cower"; act(e, "cower"); return; }
  const r = set(e, "flee", 300); r.fear = e.location; act(e, "flee"); fx(e.dimension, "alarm", mid(e, 2.2));
}
export function initPeople() {
  world.beforeEvents.entityHurt.subscribe((ev) => {
    const e = ev.hurtEntity; if (e.typeId !== "hh:citizen") return; const by = ev.damageSource.damagingEntity;
    if (by?.typeId === "minecraft:player") { ev.cancel = true; const n = ev.damage >= 6 ? 2 : 1; system.run(() => attempt(() => struck(e, by, n))); }
    else { const h = e.getComponent("minecraft:health"); if (h && ev.damage >= h.currentValue) { ev.cancel = true; system.run(() => attempt(() => { h.resetToMaxValue(); knockout(e); })); } }
  });
  onHit((e, amount, by) => { if (e.typeId === "hh:citizen") { struck(e, by, amount >= 6 ? 3 : 2); return false; } });
  world.afterEvents.entityRemove.subscribe(({ removedEntityId: id }) => folk.delete(id));
  system.runInterval(tick, 1); system.runInterval(() => attempt(populate), 24);
}

// Knock out, grab, drag, load into a car, strap to a table, experiment, let go.
import { system, world } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { add, alive, attempt, clamp, ding, dist, dot, flat, fx, holding, later, mid, norm, now, pose, prefs, shake, sound, sub, take, title, v3, yawTo } from "./lib.js";
import { HELD, JOBS, act, alarm, jobOf, onCaught, onKnockout, rec, set, speak, wake } from "./people.js";
import { news, tapEvent } from "./events.js";
import { heat, file, money } from "./fame.js";
import { who } from "./talk.js";
import { inLab, labs } from "./world.js";
import { isCar, onLeave, riding } from "./traffic.js";
import { SAPS, SUBJECT, experiment } from "./subjects.js";

const drags = new Map();                                      // player id -> {p, e}
export const dragging = (p) => drags.get(p.id)?.e;
const TABLE = (b) => b?.typeId === "hh:table_foot" || b?.typeId === "hh:table_head", HEADWARD = { north: [0, 1], south: [0, -1], east: [-1, 0], west: [1, 0] };
const say = (p, t) => { if (prefs(p).hud) p.onScreenDisplay.setActionBar(t); };
const free = (p) => attempt(() => p.playAnimation("animation.hh.player.none", { controller: "hh.pose", blendOutTime: 0.1 }));

export function grab(p, e) {
  const r = rec(e); if (r.s === "drag" || drags.has(p.id)) return; if (r.s !== "out" && r.s !== "captive" && r.s !== "ride" && r.s !== "table") { say(p, "§eKnock them out first: three hits, or one from behind"); return ding(p, "ui.deny"); }
  set(e, "drag"); act(e, "drag"); r.t = 0; drags.set(p.id, { p, e, t: 0 }); pose(p, "player.grab"); later(7, () => drags.has(p.id) && pose(p, "player.drag", { blendOutTime: 0.1 })); sound(p.dimension, "captive.drag", p.location); say(p, "§6Dragging. §7Sneak to let go. Tap a table to strap them down, or a car to load them in.");
}
export function release(p, quiet) {
  const d = drags.get(p.id); if (!d) return; drags.delete(p.id); free(p); attempt(() => p.removeEffect("slowness")); if (alive(d.e) && rec(d.e).s === "drag") { set(d.e, "out", 900); act(d.e, "out"); if (!quiet) sound(p.dimension, "captive.drag", p.location, 0.8); if (inLab(d.e.location) && !quiet) say(p, "§7They stay in the laboratory when they wake up"); } return d.e;
}
function pull(d) {
  const { p, e } = d; d.t++;
  if (!alive(p) || !alive(e) || p.dimension.id !== e.dimension.id) { drags.delete(p?.id); if (alive(p)) free(p); return; }
  const car = riding(p); if (car) return load(p, car);          // got in with somebody in tow: they come along
  if (p.isSneaking && d.t > 12) return release(p);
  // The body trails like something on a short rope, and swings round behind whoever walks.
  const a = p.location, b = e.location, v = p.getVelocity(), go = Math.hypot(v.x, v.z), yaw = (p.getRotation().y * Math.PI) / 180, back = { x: Math.sin(yaw), z: -Math.cos(yaw) }; let x = b.x - a.x, z = b.z - a.z, l = Math.hypot(x, z) || 1; x /= l; z /= l;
  const k = go > 0.03 ? 0.12 : 0.03; x += (back.x - x) * k; z += (back.z - z) * k; l = Math.hypot(x, z) || 1; x /= l; z /= l;
  const R = 1.55, tx = a.x + x * R, tz = a.z + z * R, dx = tx - b.x, dz = tz - b.z, far = Math.hypot(dx, dz), w = e.getVelocity();
  if (far > 3 || Math.abs(a.y - b.y) > 1.6) attempt(() => e.teleport(v3(tx, a.y + 0.05, tz))); else { const s = Math.min(1, 0.6 / (far || 1)); e.applyImpulse(v3(dx * s - w.x, a.y - b.y > 0.4 ? 0.3 - w.y : 0, dz * s - w.z)); }
  attempt(() => e.setRotation({ x: 0, y: (Math.atan2(-x, z) * 180) / Math.PI }));
  if (d.t % 10 === 0) { p.addEffect("slowness", 30, { amplifier: 1, showParticles: false }); if (go > 0.03) { sound(p.dimension, "captive.drag", b, 0.9 + Math.random() * 0.2, 0.5); fx(p.dimension, "exhaust", add(b, v3(x, 0.1, z), 0.8), { dx: x, dy: 0.2, dz: z }, true); } }
  if (d.t % 40 === 20) { if (d.t < 200) pose(p, "player.drag", { blendOutTime: 0.1 }); if (!inLab(a)) alarm(b, p, 17); }
}

// ---- table ----------------------------------------------------------------------------------------------------------
function tableOf(b) {
  const d = b.permutation.getState("minecraft:cardinal_direction"), [hx, hz] = HEADWARD[d], foot = b.typeId === "hh:table_foot" ? b.location : { x: b.location.x - hx, y: b.location.y, z: b.location.z - hz };
  return { at: v3(foot.x + 0.5 + hx * 0.5, foot.y + 0.85, foot.z + 0.5 + hz * 0.5), yaw: yawTo({ x: hx, z: hz }, { x: 0, z: 0 }) };
}
export const onTable = (dim, t) => dim.getEntities({ type: "hh:citizen", location: t.at, maxDistance: 1.4 }).find((e) => rec(e).s === "table");
export function strap(p, e, t) {
  release(p, true); const r = set(e, "table"); r.bed = t; act(e, "table"); e.clearVelocity(); e.teleport(t.at, { rotation: { x: 0, y: t.yaw } }); attempt(() => { e.setDynamicProperty("hh:bed", JSON.stringify(t)); }); sound(p.dimension, "captive.strap", t.at); fx(p.dimension, "treat", add(t.at, v3(0, 0.6, 0))); say(p, "§6Strapped in. §7Tap to choose a serum."); later(12, () => menu(p, e));
}
export async function menu(p, e) {
  if (!alive(e) || rec(e).s !== "table") return; ding(p, "ui.select"); const w = who(e), f = new ActionFormData().title("Operating table").body(`§7Subject: §f${w.name}§7, ${JOBS[jobOf(e)].toLowerCase()}, ${w.cover} cover\n§7Choose what goes in. Every dose changes a person differently.\n`), S = Object.keys(SAPS);
  for (const s of S) f.button(`§l${SAPS[s]}§r\n§8${SUBJECT["human_" + s][0]}`, `textures/hh/ui/${s}`); f.button("Unstrap and drag"); f.button("Let them go");
  const r = await f.show(p); if (r.canceled || !alive(e) || rec(e).s !== "table") return;
  if (r.selection < S.length) return inject(p, e, S[r.selection]); if (r.selection === S.length) { attempt(() => e.setDynamicProperty("hh:bed", undefined)); return grab(p, e); }
  attempt(() => e.setDynamicProperty("hh:bed", undefined)); const q = set(e, "flee", 400); q.fear = e.location; act(e, "flee"); say(p, "§7They run for the door");
}
export function inject(p, e, sap) {
  const r = rec(e); if (r.s === "change") return; if (r.s !== "table" && r.s !== "out" && r.s !== "captive") { say(p, "§eKnock them out first"); return ding(p, "ui.deny"); }
  r.lift = r.s === "table"; set(e, "change"); pose(p, "player.inject"); fx(p.dimension, "vein_glow", e.location, { r: 1, g: 0.6, b: 0.3 }); fx(p.dimension, "heartbeat", mid(e, 0.8), { r: 1, g: 0.6, b: 0.3 }); sound(p.dimension, "sap.heartbeat", e.location); sound(p.dimension, "sap.inject", e.location); fx(p.dimension, "inject_pop", mid(e, 0.5), { r: 1, g: 0.8, b: 0.3 }); experiment(p, e, sap);
}

// ---- cars -------------------------------------------------------------------------------------------------------------
const cargo = (car) => attempt(() => car.getComponent("minecraft:rideable").getRiders().filter((e) => e.typeId === "hh:citizen"), []) ?? [];
function load(p, car) {
  const e = release(p, true); if (!e) return; const ride = car.getComponent("minecraft:rideable"); set(e, "ride"); act(e, "ride");
  if (ride.seatCount - ride.getRiders().length < (riding(p) ? 1 : 2) || !ride.addRider(e)) { set(e, "out", 900); act(e, "out"); return say(p, "§eNo room in this one"); } attempt(() => car.setDynamicProperty("hh:own", now())); sound(p.dimension, "car.door", car.location); say(p, "§6In the car. §7Drive to a laboratory. Sneak and tap the car to pull them out.");
}
function unload(p, car) { const e = cargo(car)[0]; if (!e) return false; car.getComponent("minecraft:rideable").ejectRider(e); sound(p.dimension, "car.door", car.location); later(2, () => { if (!alive(e)) return; attempt(() => e.teleport(add(p.location, v3(0, 0.1, 0)))); rec(e).s = "ride"; grab(p, e); }); return true; }

export function station(p, block) {
  if (TABLE(block)) { const t = tableOf(block), e = dragging(p), on = onTable(p.dimension, t); if (on) return void menu(p, on); if (e) return strap(p, e, t); say(p, "§7Empty table. Drag somebody here, or use a dose on an animal in the cells."); return ding(p, "ui.deny"); }
  supplies?.(p);
}
let supplies; export const onSupplies = (fn) => { supplies = fn; };

const sapIn = (p) => { const k = holding(p)?.replace("hh:", ""); return k && k in SAPS ? k : undefined; }, touched = new Map();
function touch(p, e) {
  if (now() - (touched.get(p.id) ?? -9) < 6) return; touched.set(p.id, now()); const s = rec(e).s, sap = sapIn(p);
  if (tapEvent(p, e)) return; if (["walk", "keep", "watch"].includes(s) && !drags.has(p.id)) return speak(p, e, news()); if (drags.get(p.id)?.e.id === e.id) return void release(p); if (sap && (s === "table" || s === "out" || s === "captive")) return useSap(p, sap, e); if (s === "table") return void menu(p, e); grab(p, e);
}
export function initCaptive() {
  onKnockout((e, by) => { if (by?.typeId === "minecraft:player") say(by, "§6Out cold. §7Tap them to grab and drag"); });
  onCaught((cop, p) => { const f = file(p); if (f.heat >= 1) { const fine = Math.min(f.money, Math.ceil(f.heat)); money(p, -fine); heat(p, -5); title(p, "§9Arrested", fine ? `Fined ${fine} doses of credit` : "Let off with a warning", 50); } const e = release(p, true); if (e) { set(e, "out", 60); say(p, "§cThe police pulled them away from you"); } attempt(() => p.addEffect("slowness", 40, { amplifier: 2, showParticles: false })); });
  // Getting out beside a laboratory brings the passenger along, so nobody has to hunt for a button.
  onLeave((p, car) => { if (!cargo(car).length) return; const l = car.location, home = labs().some((b) => Math.hypot(b.door[0] - l.x, b.door[2] - l.z) < 22); if (home) later(6, () => unload(p, car)); else say(p, "§7Somebody is still in the car. Sneak and tap it to pull them out."); });
  // Two ways in: the interact event, and the entity's own touch event behind the on-screen button. Whichever comes first counts.
  world.afterEvents.dataDrivenEntityTrigger.subscribe(({ entity: e, eventId }) => {
    if (eventId !== "hh:touch") return; let best, s = 0.3; for (const p of e.dimension.getPlayers({ location: e.location, maxDistance: 7 })) { const h = p.getHeadLocation(), k = dot(norm(sub(mid(e, 0.5), h)), p.getViewDirection()); if (k > s || drags.get(p.id)?.e.id === e.id) { best = p; s = k; } } if (best) attempt(() => touch(best, e));
  }, { entityTypes: ["hh:citizen"], eventTypes: ["hh:touch"] });
  world.beforeEvents.playerInteractWithEntity.subscribe((ev) => {
    const { player: p, target: e, itemStack: i } = ev, held = drags.get(p.id), sap = i?.typeId?.startsWith("hh:") && i.typeId.slice(3) in SAPS ? i.typeId.slice(3) : undefined;
    if (isCar(e)) { if (held) { ev.cancel = true; system.run(() => attempt(() => load(p, e))); } else if (p.isSneaking && cargo(e).length) { ev.cancel = true; system.run(() => attempt(() => unload(p, e))); } return; }
    if (e.typeId !== "hh:citizen") { if (sap) { ev.cancel = true; system.run(() => useSap(p, sap, e)); } return; }
    ev.cancel = true; system.run(() => attempt(() => touch(p, e)));
  });
  world.afterEvents.playerPlaceBlock.subscribe(({ block, player }) => { if (block.typeId !== "hh:table_foot") return; const d = block.permutation.getState("minecraft:cardinal_direction"), [x, z] = HEADWARD[d], h = attempt(() => block.offset(v3(x, 0, z))); if (h?.isAir) h.setPermutation(attempt(() => blockPerm("hh:table_head", d))); else say(player, "§7The table needs a second free block for the head end"); });
  world.afterEvents.playerLeave.subscribe(({ playerId }) => drags.delete(playerId));
  system.runInterval(() => {
    for (const d of [...drags.values()]) attempt(() => pull(d));
    if (now() % 10) return;                                   // people on tables stay on them, also after the world was reloaded
    for (const p of world.getAllPlayers()) for (const e of attempt(() => p.dimension.getEntities({ type: "hh:citizen", location: p.location, maxDistance: 24 }), []) ?? []) { const r = rec(e); if (r.s !== "table") continue; r.bed ??= attempt(() => JSON.parse(String(e.getDynamicProperty("hh:bed")))); if (!r.bed) { set(e, "out", 600); act(e, "out"); } else if (dist(e.location, r.bed.at) > 0.25) attempt(() => e.teleport(r.bed.at, { rotation: { x: 0, y: r.bed.yaw } })); }
  }, 1);
}
import { BlockPermutation } from "@minecraft/server";
const blockPerm = (id, d) => BlockPermutation.resolve(id, { "minecraft:cardinal_direction": d });
/** A sap from the hand: on a person who is out or strapped down, or on any animal the lab can change. */
export function useSap(p, sap, e) {
  if (!alive(e)) return; const { canGraft } = subj; if (e.typeId === "hh:citizen") { const s = rec(e).s; if (s !== "table" && s !== "out" && s !== "captive") return say(p, "§eKnock them out first"); if (p.getGameMode() !== "Creative" && !take(p, sap)) return; return inject(p, e, sap); }
  if (!canGraft(e)) return say(p, "§eThat cannot take a dose. Zombies, wolves, skeletons and people can."); if (p.getGameMode() !== "Creative" && !take(p, sap)) return; pose(p, "player.inject"); sound(p.dimension, "sap.inject", e.location); experiment(p, e, sap);
}
import * as subj from "./subjects.js";

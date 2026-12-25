// The event desk: a robbery with police, a fire with engines, ambulance and trapped people, and a graft gone wrong. Heroes and players can both end one.
import { system, world } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { CITY } from "./data/city.js";
import { FEET, G, TD, TW, eastbound, plan, tileAt } from "./plan.js";
import { add, alive, attempt, clamp, ding, dir, dist, flat, fx, ground, hurt, later, mid, norm, now, onHit, overworld, pick, pose, prefs, push, quality, shake, sound, sub, title, v3, yawTo } from "./lib.js";
import { anchor, at, builtAt, inLab, isBuilt, local } from "./world.js";
import { act, alarm, face, gather, kerb, move, person, rec, remove, set, walk } from "./people.js";
import { obstacles } from "./traffic.js";
import { say, who } from "./talk.js";
import { bump, fame, file, heat, money, stand } from "./fame.js";
import { call, credit, heroHits } from "./heroes.js";
import { glyph, hudPart, onPower } from "./powers/index.js";

const SHOP = { bank: "First Orchard Bank", coffee: "the coffee shop", books: "the bookshop", diner: "the diner", noodle: "the noodle bar", pharm: "the pharmacy", bakery: "the bakery", music: "the record shop", flower: "the florist", pizza: "the pizzeria", barber: "the barber", tools: "the hardware shop", bar: "the bar", hotel: "the hotel", deli: "the bodega", suds: "the laundromat", theatre: "the theatre" };
export const shopName = (k) => SHOP[k.replace(/\d+$/, "")];
/** Doors people know by name in the home city, and shop counters everywhere else. Local coordinates. */
export function doors(l, r0, r1) {
  const o = []; for (const [k, v] of Object.entries(CITY.core.places)) if (shopName(k) && Array.isArray(v)) o.push({ name: shopName(k), x: v[0], z: v[2] });
  const [ti, tj] = tileAt(l.x, l.z); for (let i = ti - 1; i <= ti + 1; i++) for (let j = tj - 1; j <= tj + 1; j++) { const T = isBuilt(i, j) && plan(i, j); if (T && T.kind !== "core") for (const [, x, , z] of T.keep) { const u = x + i * TW, w = z + j * TD, ax = ((u % TW) + TW) % TW, az = ((w % TD) + TD) % TD, sx = Math.min(Math.abs(ax - 22.5), Math.abs(ax - TW - 1.5)), sz = Math.min(Math.abs(az - 14.5), Math.abs(az - TD - 1.5)); o.push(sx < sz ? { name: "a corner shop", x: Math.abs(ax - 22.5) < Math.abs(ax - TW - 1.5) ? i * TW + 23.5 : (i + 1) * TW + 0.5, z: w } : { name: "a corner shop", x: u, z: Math.abs(az - 14.5) < Math.abs(az - TD - 1.5) ? j * TD + 15.5 : (j + 1) * TD + 0.5 }); } }
  return o.filter((q) => { const d = Math.hypot(q.x - l.x, q.z - l.z); return d >= r0 && d <= r1 && builtAt(q.x, q.z); });
}
let E; export const event = () => E; let after = 0;
export const news = () => (E && !E.over ? E.kind : now() < after ? "after" : "");

// ---- emergency vehicles -------------------------------------------------------------------------------------------------
const fleet = new Set();
/** Drives in along the nearest road with lights and siren, brakes, and the crew gets out. */
function dispatch(kind, ev, jobs, then) {
  const l = local(ev.at), i = Math.round((l.x - 12) / TW), j = Math.round((l.z - 8) / TD), ave = Math.abs(l.x - i * TW - 12) <= Math.abs(l.z - j * TD - 8), e0 = eastbound(j) ? 1 : -1; const back = 3 + ev.cars.length * 8; let from, to; // the second to arrive stops behind the first
  for (const [far, s] of [[52, 1], [52, -1], [34, 1], [34, -1]]) { if (ave) { const x = i * TW + (s > 0 ? 7 : 17); from = { x, z: l.z - s * far }; to = { x, z: l.z - s * back }; } else { if (s !== e0 && far) continue; from = { x: l.x - e0 * far, z: j * TD + 8 }; to = { x: l.x - e0 * back, z: j * TD + 8 }; } if (builtAt(from.x, from.z) && attempt(() => overworld().getBlock(at(from.x, FEET, from.z))?.isAir)) break; from = undefined; }
  if (!from) from = { x: to.x, z: to.z + 0.1 }; const yaw = yawTo(from, to), car = attempt(() => overworld().spawnEntity("hh:vehicle_" + kind, at(from.x, FEET, from.z), { initialRotation: yaw })); if (!car) return then?.([]);
  car.addTag("hh_emerg"); for (const k of ["siren", "npc"]) attempt(() => car.setProperty("hh:" + k, true)); const c = { e: car, ev, from, to, yaw, v: 0.3, t: 0, kind, jobs, then, half: 3 }; fleet.add(c); obstacles.add(c); return c;
}
function drive(c) {
  if (!alive(c.e)) { fleet.delete(c); obstacles.delete(c); return; } c.t++; const e = c.e, l = local(e.location), d = { x: c.to.x - l.x, z: c.to.z - l.z }, f = Math.hypot(d.x, d.z); if (c.t % 60 === 1 && !c.quiet) sound(e.dimension, "city.siren", e.location, 1, 0.8);
  if (c.t % 7 === 0 && !c.quiet) fx(e.dimension, "siren_light", mid(e, 2.6)); if (c.parked) { if (c.leave) { const o = norm(v3(c.to.x - c.from.x, 0, c.to.z - c.from.z)); c.v = Math.min(0.5, c.v + 0.01); const v = e.getVelocity(); e.applyImpulse(v3(o.x * c.v - v.x, 0, o.z * c.v - v.z)); attempt(() => e.setProperty("hh:speed", c.v)); if (c.t > c.leave + 160 || !overworld().getPlayers({ location: e.location, maxDistance: 64 }).length) { fleet.delete(c); obstacles.delete(c); e.remove(); } } return; }
  if (f < 1.4 || c.t > 260) { if (c.t > 260 && f > 4) e.teleport(at(c.to.x, FEET, c.to.z)); c.parked = true; c.v = 0; const v = e.getVelocity(); e.applyImpulse(v3(-v.x, 0, -v.z)); attempt(() => { e.setProperty("hh:speed", 0); e.setProperty("hh:npc", false); }); sound(e.dimension, "car.door", e.location); fx(e.dimension, "skid", e.location); c.then?.(c.jobs.map((job, n) => { const s = sub(c.ev.at, e.location), side = norm(v3(s.x, 0, s.z)), w = add(add(e.location, side, 2.4), v3(-side.z, 0, side.x), n * 1.6 - 0.8), p = attempt(() => person(e.dimension, v3(w.x, e.location.y, w.z), job)); if (p) { const r = rec(p); r.s = "crew"; r.yaw = c.yaw; c.ev.crew.push(p); } return p; }).filter(Boolean)); return; }
  c.v = Math.min(0.62, c.v + 0.02, Math.sqrt(0.05 * f) + 0.05); const n = { x: d.x / f, z: d.z / f }, v = e.getVelocity(); e.applyImpulse(v3(n.x * c.v - v.x, 0, n.z * c.v - v.z)); if (f > 6 && Math.abs(((yawTo(c.from, c.to) - c.yaw + 540) % 360) - 180) > 1) e.setRotation({ x: 0, y: c.yaw }); attempt(() => e.setProperty("hh:speed", Math.round(c.v * 20) / 20));
}
/** Crew orders: walk there, then do that. */
function order(p, to, how, fn) { const r = rec(p); r.s = "crew"; r.job = { to, how, fn, at: now() }; act(p, "move"); }
function crews(ev) { for (const p of ev.crew) { if (!alive(p)) continue; const r = rec(p), j = r.job; if (!j) continue; const t = alive(j.to) ? j.to.location : j.to.location ? null : j.to; if (!t) { r.job = undefined; continue; } const l = p.location, dx = t.x - l.x, dz = t.z - l.z, d = Math.hypot(dx, dz), reach = j.reach ?? (j.how === "hose" ? 6.5 : 1.6); if (d > reach && !j.there) { if (now() - j.at > 160) { p.teleport(v3(t.x - (dx / d) * (reach - 0.3), t.y, t.z - (dz / d) * (reach - 0.3))); continue; } face(r, (Math.atan2(-dx, dz) * 180) / Math.PI); move(p, dx, dz, 0.24); continue; } if (!j.there) { j.there = now(); act(p, j.how === "hose" ? "work" : j.how); } face(r, (Math.atan2(-dx, dz) * 180) / Math.PI); if (j.fn?.(p, now() - j.there) === false) { r.job = undefined; act(p, "move"); } } }

// ---- shared parts -------------------------------------------------------------------------------------------------------
const near = (ev, r = 90) => overworld().getPlayers({ location: ev.at, maxDistance: r }), tellAll = (ev, t) => { for (const p of near(ev, 120)) p.sendMessage(t); };
function open(kind, where, extra) { E = { kind, at: where, t0: now(), foes: [], hurt: [], safe: new Set(), crew: [], cars: [], help: new Map(), ...extra }; for (const p of near(E, 120)) { ding(p, "story.sting", 1, 0.5); p.sendMessage(`§e${extra.head}§r §7${extra.sub}`); } later(30, () => E && call(E)); return E; }
const assist = (p, n = 1) => { if (E && p?.typeId === "minecraft:player") E.help.set(p.id, (E.help.get(p.id) ?? 0) + n); };
/** Ends the event, pays whoever helped, and sends everybody home a little later. */
export function close(won, by, text) {
  const ev = E; if (!ev || ev.over) return; ev.over = true; ev.won = won; after = now() + 1600; const hero = by && ["halyard", "tungsten"].includes(by.typeId?.slice(3)) ? by.typeId.slice(3) : undefined; credit(ev, hero); tellAll(ev, `${won ? "§a" : "§c"}${text}`);
  for (const p of world.getAllPlayers()) { const n = ev.help.get(p.id) ?? 0; if (n > 0 && won) { const k = ev.bonus?.[p.id] ? 2 : 1; fame(p, Math.min(12, 3 + n), "People saw you help"); stand(p, 4, "Claim avoided"); money(p, 2 * k); bump(p, "saves"); p.sendMessage(`§6+${2 * k} doses of credit§r §7from Halcyon Mutual`); title(p, "§aCase closed", ev.name, 40); ding(p, "ui.ready"); } }
  if (won) { gather(ev.at, 20, 120, "cheer", 10); sound(overworld(), "city.cheer", ev.at); fx(overworld(), "confetti", add(ev.at, v3(0, 2.4, 0)), {}, true); }
  later(won ? 260 : 120, () => { for (const p of ev.crew) if (alive(p)) { const r = rec(p); r.s = "walk"; r.to = undefined; r.job = undefined; act(p, "move"); } for (const c of fleet) if (c.ev === ev) { c.leave = c.t; c.quiet = !ev.arrest; attempt(() => c.e.setProperty("hh:npc", true)); } for (const e of [...ev.foes, ...(ev.props ?? [])]) if (alive(e)) attempt(() => e.remove()); for (const c of ev.hurt) if (alive(c) && rec(c).s === "crew") set(c, "walk"); if (E === ev) E = undefined; });
}

// ---- robbery ---------------------------------------------------------------------------------------------------------------
export function robbery(l) {
  const o = doors(l, 14, 70), d = o.find((q) => /Bank/.test(q.name)) && Math.random() < 0.5 ? o.find((q) => /Bank/.test(q.name)) : pick(o); if (!d) return false; const w = at(d.x, FEET, d.z), dim = overworld(); const e = attempt(() => dim.spawnEntity("hh:runner", w)); if (!e) return false; e.nameTag = "§cBindweed runner";
  const ev = open("robbery", w, { name: `Robbery at ${d.name}`, head: "Robbery in progress:", sub: `${d.name}. A Bindweed runner with a bag of cash.`, cover: pick(["Bronze", "Brass", "Verdigris"]), hp: 30, bag: 12, done: (f) => ev.gaveUp || ev.over });
  ev.foes = [e]; ev.run = { e, t: 0, s: "walk", rush: true, pace: 0.25 }; sound(dim, "city.alarm", w); sound(dim, "city.glass", w); fx(dim, "glass", add(w, v3(0, 1.4, 0))); fx(dim, "loot_bills", mid(e, 1.4)); shake(dim, w, 0.2, 0.2, 14); act(e, "flee");
  const k = attempt(() => person(dim, add(w, v3(0.6, 0, 0.6)), 4)); if (k) { const r = rec(k); r.s = "crew"; act(k, "down"); ev.hurt = [k]; ev.crew.push(k); say(k, "They took everything!", 80); } alarm(w, undefined, 14); gather(w, 22, 140, "talk", 6);
  later(120, () => !ev.over && ev.cars.push(dispatch("police", ev, [2, 2], (c) => { ev.cops = c; for (const p of c) order(p, e, "arrest", (q, t) => nab(ev, q, t)); }))); later(200, () => !ev.over && ev.cars.push(dispatch("ambulance", ev, [0], ([m]) => m && k && order(m, k, "treat", (q, t) => heal(ev, k, q, t))))); return true;
}
function robTick(ev) {
  const e = ev.foes[0], T = now(); if (!alive(e)) return close(false, undefined, "The runner is gone."); if (ev.taken) return; const l = local(e.location); ev.run.t++;
  if (ev.gaveUp) { const v = e.getVelocity(); if (Math.hypot(v.x, v.z) > 0.02) e.applyImpulse(v3(-v.x, 0, -v.z)); if (T - ev.gaveUp > 1300) { act(e, "flee"); ev.gaveUp = 0; ev.hp = 12; } return; }
  if (ev.stun > T) return; dash(ev, l); if (ev.run.t % 9 === 0) fx(e.dimension, "loot", mid(e, 1.2), {}, true); if (ev.run.t % 12 === 0) fx(e.dimension, "brawl_dust", e.location, {}, true);
  for (const c of ev.cops ?? []) if (alive(c) && dist(c.location, e.location) < 2 && !(ev.tackle > T)) { ev.tackle = T + 60; bruise(ev, 9, c); }
  if (T - ev.t0 > 2200 || !overworld().getPlayers({ location: e.location, maxDistance: 120 }).length) { fx(e.dimension, "brawl_dust", e.location); fx(e.dimension, "loot_bills", mid(e, 1)); e.remove(); close(false, undefined, "The runner got away with the money."); }
}
/** Runs along the pavements, round or over whatever stands in the way. */
function dash(ev, l) {
  const r = ev.run, T = now(); if (!ev.out) { const k = kerb(l), dx = k.x - l.x, dz = k.z - l.z; if (Math.hypot(dx, dz) > 0.5 && T - ev.t0 < 60) { face(r, (Math.atan2(-dx, dz) * 180) / Math.PI); return move(r.e, dx, dz, r.pace); } ev.out = true; }
  if (T % 8 === 0) { if (r.px !== undefined && !(r.wait > T) && Math.hypot(l.x - r.px, l.z - r.pz) < 0.7) { r.jam = (r.jam ?? 0) + 1; r.side = r.jam % 2 ? 1 : -1; r.round = T + 14; if (r.jam % 3 === 0) r.e.applyImpulse(v3(0, 0.45, 0)); if (r.jam > 6) { r.jam = 0; [r.from, r.to] = [r.to, r.from]; } } else if (T > (r.round ?? 0) + 20) r.jam = 0; r.px = l.x; r.pz = l.z; }
  if (!r.to || T > (r.round ?? 0)) return walk(r, l); const y = (r.yaw * Math.PI) / 180, f = { x: -Math.sin(y), z: Math.cos(y) }; move(r.e, f.x * 0.35 - f.z * r.side, f.z * 0.35 + f.x * r.side, r.pace);
}
/** Any blow: fists, powers, a car, an officer or a hero. */
function bruise(ev, n, by) {
  const e = ev.foes[0]; if (!alive(e) || ev.gaveUp || ev.over) return; ev.hp -= n; ev.stun = now() + 12; ev.bag = Math.max(0, ev.bag - 2); fx(e.dimension, "loot_bills", mid(e, 1.3)); fx(e.dimension, "brawl_stars", mid(e, 1.5)); pose(e, "npc.hurt"); if (by) push(e, sub(e.location, by.location), 0.6, 0.2); assist(by, 2); if (ev.hp > 0) return;
  ev.gaveUp = now(); ev.by = by; act(e, "surrender"); say(e, pick(["Okay! Okay! I'm done!", "Not the face!", "It's insured! They're all insured!"]), 80); sound(e.dimension, "captive.out", e.location); if (by?.typeId === "minecraft:player") { by.sendMessage("§eThe runner gives up. §7Tap them to decide, or let the police take it from here."); assist(by, 3); }
  if (!ev.cops?.some(alive)) return; for (const c of ev.cops) if (alive(c)) order(c, e, "arrest", (q, t) => nab(ev, q, t));
}
function nab(ev, cop, t) { const e = ev.foes[0]; if (!alive(e)) return false; if (!ev.gaveUp) { rec(cop).job.there = undefined; return; } if (t === 1) { act(e, "arrest"); say(cop, "Hands where I can see them.", 60); sound(cop.dimension, "captive.strap", e.location); } if (t < 70) return; ev.taken = true; ev.arrest = true; fx(e.dimension, "loot", mid(e, 1)); e.remove(); close(true, ev.by, `The money is back where it belongs. ${who(cop).name} made the arrest.`); return false; }
async function decide(p, ev) {
  const r = await attempt(() => new ActionFormData().title("The runner").body("§7On their knees, hands up, pockets full.\n\nHolding them for the police earns a name on the street and at Halcyon. Letting them go earns cash, and word gets around.").button("Hold them for the police", "textures/hh/ui/mission").button("Let them go and split the cash", "textures/hh/ui/perennial").button("Leave it").show(p)); if (!r || r.canceled || ev.over || !ev.gaveUp) return; const e = ev.foes[0]; if (!alive(e)) return;
  if (r.selection === 0) { assist(p, 4); ev.by = p; later(20, () => { if (ev.over) return; if (!ev.cops?.some(alive)) { ev.taken = true; e.remove(); close(true, p, "The runner is in custody."); } }); } else if (r.selection === 1) { money(p, 4); fame(p, -8, "You let the runner go for a cut"); heat(p, 1, "accomplice"); stand(p, -6); fx(p.dimension, "loot_bills", mid(p, 1.4)); sound(p.dimension, "city.register", p.location); ev.help.delete(p.id); ev.gaveUp = 0; ev.hp = 99; ev.t0 = now() - 1800; act(e, "flee"); say(e, "Pleasure doing business!", 60); }
}

// ---- fire --------------------------------------------------------------------------------------------------------------------
export function fire(l) {
  const o = doors(l, 12, 60).filter((q) => !/Bank/.test(q.name)), d = pick(o); if (!d) return false; const w = at(d.x, FEET, d.z), dim = overworld(), up = [0, 4, 8].map((h) => add(w, v3(0, h, 0))), cover = pick(["Bronze", "Bronze", "Brass", "Verdigris"]);
  const ev = open("fire", w, { name: `Fire at ${d.name}`, head: "Fire:", sub: `${d.name}. Somebody is still inside.`, cover, heat: 100, spots: [up[0], add(up[0], v3(1.6, 0.4, 0)), add(up[0], v3(-1.6, 0.4, 0)), up[1], up[2]] });
  const k = attempt(() => person(dim, add(w, v3(0.4, 0, 0.2)), 7)); if (k) { const r = rec(k); r.s = "crew"; act(k, "down"); ev.hurt = [k]; ev.crew.push(k); say(k, "Help! I can't... I can't see!", 90); } ev.safe = new Set(); ev.rescue = (c, by) => carry(ev, c, by); sound(dim, "city.glass", w); fx(dim, "glass", add(w, v3(0, 5, 0))); fx(dim, "flame_boom", add(w, v3(0, 2, 0)), { rad: 2 }); sound(dim, "flame.boom", w); alarm(w, undefined, 10); gather(w, 24, 400, "talk", 8);
  later(90, () => !ev.over && ev.cars.push(dispatch("engine", ev, [1, 1, 1], (c) => c.forEach((p, i) => order(p, add(w, v3((i - 1) * 2, 0, 0)), "hose", (q) => spray(ev, q)))))); later(190, () => !ev.over && ev.cars.push(dispatch("ambulance", ev, [0, 0], (c) => { ev.medics = c; tend(ev); }))); return true;
}
function spray(ev, p) { if (ev.over) return false; const t = now(), from = mid(p, 1.4), to = add(ev.spots[Math.floor(t / 50) % ev.spots.length], v3(0, 0.8, 0)), d = sub(to, from), f = Math.hypot(d.x, d.z), a = norm(v3(d.x, d.y + f * 0.35, d.z)); if (t % 2 === 0) fx(p.dimension, "hose", from, dir(a)); if (t % 8 === 0) fx(p.dimension, "splash", to, {}, true); if (t % 30 === 0) { sound(p.dimension, "city.hose", from, 1, 0.5); fx(p.dimension, "steam", to, {}, true); } ev.heat -= 0.045; }
function fireTick(ev) {
  const T = now(), dim = overworld(), k = clamp(ev.heat / 100, 0, 1), n = Math.max(1, Math.ceil(ev.spots.length * k)); if (T % 5 === 0) fx(dim, "fire_big", ev.spots[(T / 5) % n | 0]); if (T % 11 === 0) fx(dim, "fire_smoke", add(ev.spots[Math.min(n - 1, 3)], v3(0, 1.5, 0))); if (T % 9 === 0) fx(dim, "fire_ember", ev.spots[(T / 9) % n | 0], {}, true); if (T % 40 === 0) sound(dim, "city.fire", ev.at, 1, 0.4 + k * 0.6);
  if (T % 20 === 0) for (const p of dim.getPlayers({ location: ev.at, maxDistance: 2.2 })) if (k > 0.3) attempt(() => p.setOnFire(2)); const c = ev.hurt[0]; if (alive(c) && !ev.safe.has(c.id) && T % 90 === 0) { say(c, pick(["Somebody!", "Over here!", "It's getting hot!"]), 60); fx(dim, "alarm", mid(c, 1.6)); }
  if (c && alive(c) && !ev.safe.has(c.id) && T - ev.t0 > 1100) carry(ev, c, ev.crew.find((q) => alive(q) && q !== c)); if (ev.heat <= 0) { for (const s of ev.spots) { fx(dim, "steam", s); fx(dim, "fire_smoke", s, {}, true); } sound(dim, "flame.out", ev.at); close(true, ev.by, ev.safe.size || !c ? "The fire is out and everybody is breathing." : "The fire is out."); } else if (T - ev.t0 > 3600) close(false, undefined, "The building burned. Halcyon will be in touch.");
}
/** Out of the smoke and over to the paramedics. */
function carry(ev, c, by) {
  if (ev.safe.has(c.id)) return; ev.safe.add(c.id); const dim = c.dimension, l = local(ev.at), out = Math.abs(((l.x % TW) + TW) % TW - 12) < Math.abs(((l.z % TD) + TD) % TD - 8) + 14 ? v3(Math.sign(Math.round((l.x - 12) / TW) * TW + 12 - l.x) || 1, 0, 0) : v3(0, 0, Math.sign(Math.round((l.z - 8) / TD) * TD + 8 - l.z) || 1), to = add(add(ev.at, out, 2.6), v3(out.z, 0, out.x), 5.5);
  if (by?.typeId === "minecraft:player") { assist(by, 5); by.sendMessage("§aYou got them out. §7The paramedics will take it from here."); } if (by?.typeId === "hh:halyard") for (let i = 0; i < 12; i++) later(i * 2, () => alive(c) && fx(dim, "tele_grip", mid(c, 0.9), { rad: 1.1 })); ev.by = by; const from = c.location; for (let i = 1; i <= 24; i++) later(i, () => alive(c) && attempt(() => c.teleport(add(from, sub(to, from), i / 24))));
  later(26, () => { if (!alive(c)) return; say(c, by?.typeId === "minecraft:player" ? "You came back for me." : "Thank you. Thank you.", 80); ev.wait = c; tend(ev); });
}
/** The first free paramedic goes to whoever is out and waiting, whichever of the two arrives last. */
function tend(ev) { const c = ev.wait, m = (ev.medics ?? []).find(alive); if (!m || !alive(c)) return; ev.wait = undefined; order(m, c, "treat", (x, t) => heal(ev, c, x, t)); }
function heal(ev, c, m, t) { if (!alive(c)) return false; if (t % 18 === 0) { fx(m.dimension, "treat", mid(c, 0.6)); } if (t === 20) say(m, pick(["Pulse is fine. Look at me. Good.", "Deep breath. And again."]), 60); if (t < 110) return; ev.safe.add(c.id); rec(c).s = "crew"; act(c, "talk"); return false; }

// ---- a graft gone wrong ------------------------------------------------------------------------------------------------------
export function loose(l, boss) {
  const o = doors(l, 20, 60), d = pick(o); if (!d) return false; const w = at(d.x, FEET, d.z), k = boss ? "human_wildtype" : pick(["zombie_wildtype", "wolf_wildtype", "human_wildtype"]), e = attempt(() => overworld().spawnEntity("hh:subject_" + k, w)); if (!e) return false; if (boss) attempt(() => e.addEffect("health_boost", 20000, { amplifier: 24, showParticles: false })); e.nameTag = boss ? "§dThe Orchard Street Shatter" : "§dRunaway graft"; later(3, () => attempt(() => e.getComponent("minecraft:health").resetToMaxValue()));
  const ev = open("loose", w, { name: boss ? "The Orchard Street Shatter" : "A runaway graft", head: boss ? "Contract:" : "Runaway graft:", sub: `near ${d.name}. Unlicensed, unstable and angry.`, cover: "Brass", boss }); ev.foes = [e]; fx(overworld(), "wildtype_burst", mid(e, 1)); fx(overworld(), "wildtype_shock", mid(e, 1)); sound(overworld(), "subject.split", w); alarm(w, undefined, 20);
  later(150, () => !ev.over && ev.cars.push(dispatch("police", ev, [2, 2], (c) => { for (const p of c) order(p, add(ev.at, v3(0, 0, 0)), "cower", () => {}); }))); return true;
}
function looseTick(ev) { const e = ev.foes[0]; if (alive(e)) { ev.at = e.location; if (now() % 50 === 0) fx(e.dimension, "mutation_leak", e.location); if (now() - ev.t0 > 4200) { e.remove(); close(false, undefined, "It got into the tunnels. Somebody will find it, or it will find somebody."); } return; } close(true, ev.by, "Contained. Halcyon is already denying it was one of theirs."); }

export const KINDS = { robbery: ["Robbery", robbery], fire: ["Fire", fire], loose: ["Runaway graft", loose] };
export function start(kind, p, boss) { if (E) return false; return KINDS[kind][1](local(p.location), boss) === true; }
/** Taps on people and things that belong to an event. True when the tap was used. */
export function tapEvent(p, e) { const ev = E; if (!ev || ev.over) return false; if (e.typeId === "hh:runner") { if (ev.gaveUp) decide(p, ev); return true; } if (ev.kind === "fire" && ev.hurt[0]?.id === e.id && !ev.safe.has(e.id)) { pose(p, "player.grab"); sound(p.dimension, "captive.drag", e.location); carry(ev, e, p); return true; } return rec(e).s === "crew"; }
export const ARROW = (p, to) => { const d = sub(to, p.location), a = ((((Math.atan2(-d.x, d.z) * 180) / Math.PI - p.getRotation().y) % 360) + 382.5) % 360; return "↑↗→↘↓↙←↖"[Math.floor(a / 45) % 8]; };
export function initEvents() {
  onHit((t, n, by) => { if (t.typeId === "hh:runner") { if (E && E.foes[0]?.id === t.id) bruise(E, n, by); return false; } if (E?.kind === "loose" && E.foes[0]?.id === t.id) { assist(by, 1); E.by = by; } });
  heroHits((t, n, h) => { if (E && E.foes[0]?.id === t.id) bruise(E, n, h); });
  world.beforeEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity.typeId !== "hh:runner") return; ev.cancel = true; const by = ev.damageSource.damagingEntity, n = ev.damage; system.run(() => attempt(() => E && E.foes[0]?.id === ev.hurtEntity.id && bruise(E, Math.max(4, n), by))); });
  // cold, wind, gravity and force all put a fire out; more flame does not
  onPower((p, id) => { const k = { frost: 11, air: 6, grav: 7, tele: 5, sonic: 6, ward: 4, flame: -6, heat: -4 }[id]; if (!k || E?.kind !== "fire" || E.over || flat(p.location, E.at) > 13) return; E.heat = Math.min(120, E.heat - k); if (k > 0) { assist(p, 1); E.by = p; fx(p.dimension, "steam", add(pick(E.spots), v3(0, 0.6, 0))); } });
  world.beforeEvents.playerInteractWithEntity.subscribe((ev) => { if (ev.target.typeId === "hh:runner") { ev.cancel = true; const { player: p, target: e } = ev; system.run(() => attempt(() => tapEvent(p, e))); } });
  world.afterEvents.entityRemove.subscribe(({ removedEntityId: id }) => { for (const c of [...fleet]) if (!alive(c.e)) { fleet.delete(c); obstacles.delete(c); } });
  system.runInterval(() => { for (const c of [...fleet]) attempt(() => drive(c)); const ev = E; if (!ev) return; attempt(() => crews(ev)); if (ev.over) return; attempt(() => (ev.kind === "robbery" ? robTick(ev) : ev.kind === "fire" ? fireTick(ev) : looseTick(ev))); }, 1);
  let quiet = 0; system.runInterval(() => attempt(() => { if (E || !anchor()) return void (quiet = 0); const ps = overworld().getPlayers().filter((p) => { const l = local(p.location); return builtAt(l.x, l.z) && l.y > G - 3 && l.y < G + 50 && !inLab(p.location) && file(p).heat < 3 && prefs(p).events !== false; }); if (!ps.length) return; if (++quiet < 7 || Math.random() > 0.14) return; quiet = 0; const p = pick(ps), k = pick(["robbery", "robbery", "fire", "fire", "loose"]); start(k, p); }), 200);
  hudPart((p) => { const ev = E; if (!ev || ev.over || flat(p.location, ev.at) > 140) return ""; const to = ev.kind === "robbery" && alive(ev.foes[0]) ? ev.foes[0].location : ev.at, e = ev.foes[0]; let s = `${glyph("mission")} §e${ev.name}§r ${ARROW(p, to)} ${Math.round(flat(p.location, to))} m`; return s; });
}

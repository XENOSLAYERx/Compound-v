// Halyard and Tungsten. Each keeps their own patrol, opinions and numbers, answers calls in their own way, and will come for a player who earns it.
import { system, world } from "@minecraft/server";
import { FEET, G, TD, TW, tileAt } from "./plan.js";
import { add, alive, attempt, clamp, clear, dist, flat, fx, ground, hurt, later, line, mid, mul, norm, now, onHit, overworld, pick, pose, push, shake, sound, sub, title, v3, yawTo, around } from "./lib.js";
import { anchor, at, builtAt, inLab, local } from "./world.js";
import { arc } from "./powers/elements.js";
import { gather, rec } from "./people.js";
import { say } from "./talk.js";
import { fame, fameName, file, heat, seen, stand } from "./fame.js";

export const CAST = {
  halyard: { name: "Halyard", real: "Odalys Brandt", job: "Harbor Division", power: "Telekinesis", rgb: [0.76, 0.54, 1], speed: 0.62, start: { pop: 58, app: 34, mor: 86 },
    likes: { fire: 1, robbery: 0.6, loose: 0.9 }, note: "Former tug deckhand. Helps first, files later. Halcyon finds her expensive.",
    says: { idle: ["You eat today? Eat something.", "Tide's turning. You can smell it from here.", "If it floats, I can shift it."], land: ["Mind your heads!", "Coming down!"], go: ["That's mine. Hold tight.", "I hear it."], save: ["Got you. Breathe.", "Nobody's billing anybody. Go."], win: ["All hands accounted for.", "Sweep that glass up before somebody's kid finds it."], warn: ["Put them down. I'm asking once."], hit: ["You swing like the North River."], love: ["Good work back there. I mean it."], beat: ["All right. All right! Not today."] } },
  tungsten: { name: "Tungsten", real: "Teodor Quill", job: "Grid Division", power: "Lightning", rgb: [1, 0.78, 0.35], speed: 0.7, start: { pop: 66, app: 82, mor: 31 },
    likes: { fire: 0.55, robbery: 1, loose: 0.8 }, note: "Former lighting salesman. Superb in front of a camera. Checks your cover before your pulse.",
    says: { idle: ["Left side. My left side.", "Halcyon Mutual. We arrive before you know you're hurt.", "No autographs. One autograph."], land: ["You may applaud.", "Yes. It's me."], go: ["Is there press?", "A claim in progress. Excellent."], save: ["Policy number? Take your time. Not too much time.", "You're Bronze? ...Fine."], win: ["And that is why you pay the premium.", "Did somebody film that?"], warn: ["You're damaging insured property. Stop."], hit: ["This is a tailored coat."], love: ["I suppose you helped. A little."], beat: ["We'll call that a draw!"] } },
};
const H = {};                                                 // id -> live state
export const heroes = () => H;
const files = () => attempt(() => JSON.parse(String(world.getDynamicProperty("hh:heroes") ?? "{}")), {}) ?? {};
export const stats = (id) => ({ ...CAST[id].start, ...(files()[id] ?? {}) });
export function rate(id, d) { const f = files(), s = stats(id); for (const k in d) s[k] = clamp(s[k] + d[k], 0, 100); f[id] = s; world.setDynamicProperty("hh:heroes", JSON.stringify(f)); }
const talk = (h, k, t) => say(h.e, pick(CAST[h.id].says[k]), t), vars = (h) => { const [r, g, b] = CAST[h.id].rgb; return { r, g, b }; };

// ---- moving ------------------------------------------------------------------------------------------------------------
const lift = (h) => { if (h.up) return; h.up = true; attempt(() => { h.e.triggerEvent("hh:lift"); h.e.setProperty("hh:act", "air"); }); fx(h.e.dimension, h.id === "halyard" ? "tele_floor" : "volt_ring", h.e.location, { rad: 1.6 }); sound(h.e.dimension, "air.burst", h.e.location, 1.2, 0.7); };
function land(h, quiet) {
  if (!h.up) return; h.up = false; attempt(() => { h.e.triggerEvent("hh:land"); h.e.setProperty("hh:act", "move"); h.e.clearVelocity(); }); const dim = h.e.dimension, l = h.e.location; fx(dim, "hero_land", l); fx(dim, "hero_shine", mid(h.e, 1.9)); if (h.id === "halyard") fx(dim, "tele_floor", l, { rad: 2 }); else { fx(dim, "volt_creep", add(l, v3(0, 0.05, 0)), { rad: 1.6 }); fx(dim, "volt_sparks", mid(h.e, 1)); }
  shake(dim, l, 0.3, 0.25, 9); sound(dim, "hero.arrive", l, h.id === "halyard" ? 0.85 : 1.15); if (!quiet) { later(8, () => alive(h.e) && talk(h, "land", 60)); if (gather(h.e, 13, 100, stats(h.id).pop > 40 ? "cheer" : "talk", 6)) sound(dim, "city.cheer", l, 1, 0.6); }
}
const turn = (e, d) => attempt(() => e.setRotation({ x: 0, y: (Math.atan2(-d.x, d.z) * 180) / Math.PI }));
/** Up, over and down. Returns true on arrival. */
function fly(h, to, speed = CAST[h.id].speed) {
  const e = h.e, l = e.location, d = sub(to, l), f = Math.hypot(d.x, d.z); lift(h); if (f < 1.6 && Math.abs(d.y) < 1.4) return true;
  const dir = norm(v3(d.x, 0, d.z)), cruise = f > 9 ? Math.max(to.y + 9, A2()) : to.y, blocked = !clear(e.dimension, mid(e, 1), add(mid(e, 1), dir, 6)); let vy = clamp((cruise - l.y) * 0.12, -0.6, 0.55), s = Math.min(speed, f * 0.16 + 0.05); if (blocked && f > 3) { vy = 0.6; s *= 0.15; h.stuck = (h.stuck ?? 0) + 1; if (h.stuck > 120) { h.stuck = 0; e.teleport(add(to, v3(0, 3, 0))); } }
  const v = e.getVelocity(); e.applyImpulse(v3(dir.x * s - v.x, vy - v.y, dir.z * s - v.z)); turn(e, dir); if (now() % 2 === 0) { fx(e.dimension, "hero_trail", mid(e, 0.8), { ...vars(h), dx: -dir.x, dy: -vy, dz: -dir.z }); if (now() % 6 === 0) fx(e.dimension, h.id === "halyard" ? "tele_mote" : "volt_sparks", mid(e, 0.8), {}, true); } if (now() % 30 === 0) sound(e.dimension, "air.rush", l, h.id === "halyard" ? 0.8 : 1.2, 0.35); return false;
}
const A2 = () => at(0, G + 16, 0).y;
function step(h, to, pace = 0.17) { const e = h.e, l = e.location, d = v3(to.x - l.x, 0, to.z - l.z), f = Math.hypot(d.x, d.z); if (f < 1.2) return true; const n = norm(d), v = e.getVelocity(); e.applyImpulse(v3(n.x * pace - v.x, 0, n.z * pace - v.z)); turn(e, n); return false; }

// ---- fighting ------------------------------------------------------------------------------------------------------------
/** Tungsten strikes from where he stands. Halyard lifts the problem and puts it down hard. */
function attack(h, foe) {
  const e = h.e, dim = e.dimension, d = sub(foe.location, e.location); turn(e, d); pose(e, h.id === "halyard" ? "halyard.haul" : "tungsten.arc"); const dmg = foe.typeId === "minecraft:player" ? 4 : 9;
  if (h.id === "tungsten") { fx(dim, "volt_ball", mid(e, 1.6), { k: 0.6 }); later(7, () => { if (!alive(e) || !alive(foe)) return; const a = mid(e, 1.5), b = mid(foe, 1); arc(dim, a, b, 0.6, 3); later(2, () => alive(e) && alive(foe) && arc(dim, mid(e, 1.5), mid(foe, 1), 0.4, 1)); fx(dim, "volt_flash", b); fx(dim, "volt_star", b); fx(dim, "volt_sparks", b); fx(dim, "volt_wrap", b); sound(dim, "volt.bolt", b); land_(h, foe, dmg, 0.6, 0.15); attempt(() => foe.addEffect("slowness", 40, { amplifier: 3, showParticles: false })); }); return; }
  fx(dim, "tele_hand", mid(e, 1.5)); sound(dim, "tele.catch", e.location); const up = foe.location; for (let i = 2; i < 14; i++) later(i, () => { if (!alive(foe) || !alive(e)) return; const l = foe.location, w = add(up, v3(0, Math.min(2.4, i * 0.3), 0)); attempt(() => (foe.typeId === "minecraft:player" ? foe.applyKnockback({ x: 0, z: 0 }, 0.18) : (foe.clearVelocity(), foe.applyImpulse(mul(sub(w, l), 0.3))))); fx(dim, "tele_grip", mid(foe, 0.9), { rad: 1.1 }, i % 3 > 0); line(dim, "tele_thread", mid(e, 1.5), mid(foe, 1)); });
  later(15, () => { if (!alive(foe) || !alive(e)) return; push(foe, v3(d.x, 0, d.z), 0.7, -0.5); later(4, () => { if (!alive(foe)) return; const g = v3(foe.location.x, ground(dim, foe.location) + 0.05, foe.location.z); fx(dim, "tele_flash", mid(foe, 0.6)); fx(dim, "tele_hit", g); fx(dim, "might_dust", g, { rad: 1.6 }); sound(dim, "tele.slam", g); shake(dim, g, 0.4, 0.25, 10); land_(h, foe, dmg, 0.8, 0.2); }); });
}
function land_(h, foe, n, power, up) { if (foe.typeId === "hh:runner") { for (const f of onFoe) attempt(() => f(foe, n, h.e)); return; } attempt(() => foe.applyDamage(n, { cause: "entityAttack", damagingEntity: h.e })); push(foe, sub(foe.location, h.e.location), power, up); }
const onFoe = []; export const heroHits = (fn) => onFoe.push(fn);
function fight(h, foe) {
  const e = h.e, d = flat(e.location, foe.location), reach = h.id === "tungsten" ? 11 : 9; if (dist(e.location, foe.location) > 22) return void fly(h, add(foe.location, v3(0, 1, 0)));
  if (h.up && d < reach) { const g = ground(e.dimension, e.location, 30); if (e.location.y - g > 1.2) { e.applyImpulse(v3(-e.getVelocity().x * 0.4, -0.5 - e.getVelocity().y, -e.getVelocity().z * 0.4)); return; } land(h, true); }
  if (d > reach) return void (h.up ? fly(h, foe.location) : step(h, foe.location, 0.3)); if (d < 3.4 && !h.up) step(h, add(e.location, sub(e.location, foe.location)), 0.16); else turn(e, sub(foe.location, e.location));
  if (now() >= (h.next ?? 0) && clear(e.dimension, mid(e, 1.5), mid(foe, 1))) { h.next = now() + (h.id === "tungsten" ? 42 : 56) + Math.random() * 20; attack(h, foe); }
}

// ---- thinking -----------------------------------------------------------------------------------------------------------
/** The event desk calls both. Each decides for themselves how soon to go; Tungsten waits for the insured and the cameras. */
export function call(ev) { for (const id in H) { const h = H[id]; if (!alive(h.e) || h.s === "duel" || h.s === "hurt") continue; const want = CAST[id].likes[ev.kind] ?? 0.5, delay = Math.round((1.15 - want) * 260 * (id === "tungsten" && ev.cover === "Bronze" ? 1.6 : 1)); later(delay, () => { if (!alive(h.e) || ev.over || h.s === "duel") return; h.s = "call"; h.ev = ev; talk(h, "go", 50); fx(h.e.dimension, "hero_shine", mid(h.e, 1.9)); }); } }
function onCall(h) {
  const ev = h.ev; if (!ev || ev.over) { h.ev = undefined; h.s = "bask"; h.until = now() + 120; if (h.up) h.to = undefined; else if (ev?.won) talk(h, "win", 70); return; } const foes = (ev.foes ?? []).filter((f) => alive(f) && !ev.done?.(f)), help = (ev.hurt ?? []).find((c) => alive(c) && !ev.safe?.has(c.id));
  // Halyard goes to people first, Tungsten to the fight.
  const first = h.id === "halyard" ? help ?? foes[0] : foes[0] ?? help; if (!first) { if (h.up ? fly(h, ev.at) && (land(h), true) : true) turn(h.e, sub(ev.at, h.e.location)); return; }
  if (first === help) { if (dist(h.e.location, help.location) > 3.2) { h.up || dist(h.e.location, help.location) > 14 ? fly(h, add(help.location, v3(0, 0.2, 0))) : step(h, help.location, 0.28); return; } if (h.up) land(h, true); if (now() < (h.next ?? 0)) return; h.next = now() + 60; pose(h.e, h.id === "halyard" ? "halyard.haul" : "tungsten.arc"); talk(h, "save", 60); ev.rescue?.(help, h.e); return; }
  fight(h, first);
}
function patrol(h) {
  const e = h.e, l = e.location;
  // trouble nearby that nobody called in
  if (now() % 20 === 0) { const m = around(e.dimension, l, 24).find((q) => q.matches({ families: ["monster"] }) && !inLab(q.location) && !q.hasTag("hh_specimen")); if (m) { h.s = "brawl"; h.foe = m; h.to = undefined; return; } }
  if (h.s === "bask") { if (h.up) { const g = v3(l.x, ground(e.dimension, l, 40), l.z); if (fly(h, g, 0.4) || l.y - g.y < 1.2) land(h); } if (now() > h.until) h.s = "patrol"; return; }
  if (!h.to) { const p = overworld().getPlayers()[0]; if (!p) return; const c = local(p.location); if (h.walks-- > 0) { const x = Math.round((c.x - 1.5) / 60) * 60, near = local(l); h.to = at(clamp(near.x + (Math.random() - 0.5) * 24, near.x - 12, near.x + 12), FEET, near.z + (Math.random() - 0.5) * 24); h.mode = "walk"; h.limit = now() + 160; } else { h.walks = 1 + Math.floor(Math.random() * 3); const a = Math.random() * 6.28, r = 18 + Math.random() * 26, x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r, i = Math.round((x - 12) / TW), street = Math.random() < 0.6, X = street ? i * TW + (Math.random() < 0.5 ? 1.5 : 22.5) : x; const b = builtAt(X, z) && attempt(() => overworld().getTopmostBlock({ x: at(X, 0, 0).x, z: at(0, 0, z).z })); if (!b) return void (h.walks = 0); h.to = v3(b.location.x + 0.5, b.location.y + 1, b.location.z + 0.5); h.mode = "fly"; h.limit = now() + 500; } }
  if (now() > h.limit || (h.mode === "walk" ? step(h, h.to, 0.11) : fly(h, h.to))) { if (h.mode === "fly") land(h, l.y > at(0, G + 6, 0).y); h.to = undefined; h.s = "bask"; h.until = now() + 80 + Math.random() * 120; if (Math.random() < 0.5) later(30, () => alive(e) && h.s === "bask" && talk(h, "idle", 70)); }
}
function duel(h) {
  const p = h.foe; if (!alive(p) || file(p).heat < 2.5 || dist(p.location, h.e.location) > 70 || (now() > h.until && h.warned)) { h.s = "bask"; h.until = now() + 60; h.foe = undefined; h.warned = 0; return; } seen(p);
  if (!h.warned) { if (dist(p.location, h.e.location) > 9) return void fly(h, add(p.location, v3(0, 0.5, 0))); if (h.up) land(h, true); talk(h, "warn", 70); title(p, " ", `§e${CAST[h.id].name} wants a word with you`, 40); h.warned = now(); h.until = now() + 900; h.next = now() + 90; pose(h.e, "npc.talk"); return; } fight(h, p);
}
/** Beaten, not killed: they get up, get out, and the city hears about it. */
function beaten(h, by) { h.s = "hurt"; h.until = now() + 2400; h.foe = undefined; talk(h, "beat", 60); lift(h); fx(h.e.dimension, "hero_land", h.e.location); rate(h.id, { pop: -8, app: -5 }); if (by?.typeId === "minecraft:player") { fame(by, -10, `You beat ${CAST[h.id].name} in the street`); heat(by, 1, "hero down"); } }

function enter(id, p) { const l = local(p.location), a = Math.random() * 6.28, w = at(l.x + Math.cos(a) * 42, G + 26, l.z + Math.sin(a) * 42); attempt(() => { if (!p.dimension.getBlock(w)?.isAir) return; for (const e of overworld().getEntities({ type: "hh:" + id })) e.remove(); const e = p.dimension.spawnEntity("hh:" + id, w); e.nameTag = `§6${CAST[id].name}`; H[id] = { id, e, s: "patrol", walks: 0 }; lift(H[id]); }); }
/** For the cinematic and the yard: a hero comes down exactly here. */
export function summon(id, where, from) { attempt(() => { for (const e of overworld().getEntities({ type: "hh:" + id })) e.remove(); const e = overworld().spawnEntity("hh:" + id, from); e.nameTag = `§6${CAST[id].name}`; const h = (H[id] = { id, e, s: "arrive", walks: 0, to: where }); lift(h); }); return H[id]; }
function tick() {
  if (!anchor()) return; const T = now();
  for (const id in H) { const h = H[id]; if (!alive(h.e)) { delete H[id]; continue; } attempt(() => {
    if (h.s === "arrive") { const d = dist(h.e.location, h.to); if (d < 1.7 || fly(h, h.to, 0.8)) { land(h); h.to = undefined; h.s = "bask"; h.until = T + 160; } } else if (h.s === "call") onCall(h); else if (h.s === "duel") duel(h); else if (h.s === "brawl") { if (!alive(h.foe) || dist(h.foe.location, h.e.location) > 30) { h.s = "bask"; h.until = T + 60; } else fight(h, h.foe); } else if (h.s === "hurt") { h.e.applyImpulse(v3(0, 0.5 - h.e.getVelocity().y, 0)); if (h.e.location.y > at(0, 110, 0).y) { h.e.remove(); gone[id] = h.until; } } else patrol(h); }); }
  if (T % 40) return; const ps = overworld().getPlayers(); for (const id in CAST) {
    const h = H[id]; if (h && alive(h.e)) { if (!ps.some((p) => flat(p.location, h.e.location) < 115)) { h.e.remove(); delete H[id]; } else for (const p of ps) { const f = file(p), k = `${id}:${p.id}`; if (f.fame >= 25 && h.s === "bask" && !h.up && dist(p.location, h.e.location) < 7 && T > (met.get(k) ?? 0)) { met.set(k, T + 3600); turn(h.e, sub(p.location, h.e.location)); talk(h, "love", 80); } } continue; }
    if (T < (gone[id] ?? 0)) continue; const p = ps.find((q) => { const l = local(q.location); return l.y > G - 3 && l.y < G + 60 && builtAt(l.x, l.z); }); if (p) enter(id, p);
  }
  for (const p of ps) if (file(p).heat >= 3 && !inLab(p.location) && p.getGameMode() !== "Spectator") { const free = Object.values(H).filter((h) => alive(h.e) && ["patrol", "bask"].includes(h.s)).sort((a, b) => stats(b.id).mor - stats(a.id).mor)[0]; if (free && !Object.values(H).some((h) => h.s === "duel")) { free.s = "duel"; free.foe = p; free.warned = 0; free.until = T + 900; } }
}
const gone = {}, met = new Map();
export function initHeroes() {
  world.beforeEvents.entityHurt.subscribe((ev) => { const e = ev.hurtEntity, id = e.typeId.slice(3); if (!(id in CAST) || !e.typeId.startsWith("hh:")) return; const h = H[id], hp = e.getComponent("minecraft:health"), by = ev.damageSource.damagingEntity; if (h && h.s === "call" && by?.typeId === "minecraft:player") { ev.cancel = true; return; } /* side by side on a call: stray shots do not count */ if (hp && hp.currentValue - ev.damage <= 40) { ev.cancel = true; system.run(() => attempt(() => { hp.resetToMaxValue(); if (h && h.s !== "hurt") beaten(h, by); })); return; } if (by?.typeId === "minecraft:player") system.run(() => attempt(() => { if (!h || h.s === "hurt") return; if (h.s !== "duel") { heat(by, 3.2 - Math.min(3, file(by).heat), "you attacked a hero"); fame(by, -4); talk(h, "hit", 50); h.s = "duel"; h.foe = by; h.warned = now(); h.until = now() + 900; } })); }, { entityFilter: { families: ["adjuster"] } });
  system.runInterval(tick, 1);
}
/** After an event: the street and Halcyon both keep score, and they do not agree. */
export function credit(ev, winner) { for (const id in H) if (H[id].ev === ev) { const own = winner === id; rate(id, { pop: own ? 4 : 1, app: own ? (ev.cover === "Bronze" && id === "halyard" ? -2 : 3) : 0 }); } }

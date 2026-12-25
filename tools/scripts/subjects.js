// Laboratory subjects: zombies, wolves, skeletons and people. Each sap takes each of them somewhere different.
import { system, world } from "@minecraft/server";
import { add, alive, around, attempt, clamp, dist, fx, hurt, later, line, mid, mul, norm, now, pick, pose, push, shake, sound, sub, v3, clear, isAir } from "./lib.js";
import { act, person, rec, set } from "./people.js";

const KIND = { "minecraft:zombie": "zombie", "minecraft:husk": "zombie", "minecraft:drowned": "zombie", "minecraft:zombie_villager_v2": "zombie", "minecraft:wolf": "wolf", "minecraft:skeleton": "skeleton", "minecraft:stray": "skeleton", "minecraft:bogged": "skeleton", "hh:citizen": "human" };
const FORM = { perennial: "rootbound", wildtype: "split", daylily: "bloomed" };
export const SAPS = { perennial: "Compound X", wildtype: "Compound X Wild", daylily: "Compound X Flash" };
export const SUBJECT = {
  zombie_perennial: ["Bulwark", "A wall that walks. Slow, loyal, and the ground breaks where it hits."],
  zombie_wildtype: ["Breach", "One fist never stopped growing. It throws a shock when it is hurt."],
  zombie_daylily: ["Cinder", "Burns bright and close. Warms and heals whoever stands beside it."],
  wolf_perennial: ["Direhide", "The size of a horse. Charges with its head down and knocks targets flat."],
  wolf_wildtype: ["Splitback", "Is somewhere else before you swing."],
  wolf_daylily: ["Emberhound", "Runs with you, and makes you faster."],
  skeleton_perennial: ["Longwatch", "Shoots amber. What it hits, sticks."],
  skeleton_wildtype: ["Fourblade", "Four blades, no patience."],
  skeleton_daylily: ["Pyre", "Lifts trouble off its feet."],
  human_perennial: ["Ironwood", "Fists like brass doors and a cape to match. Follows you, and hits like a falling wall."],
  human_wildtype: ["Shatter", "Magenta in one hand, teal in the other, and it hates everybody. Shut the door."],
  human_daylily: ["Candle", "Faster than anyone alive, for four minutes. Then the person comes back."],
};
const CAP = 12, LIFE = 4 * 60 * 20;
export const canGraft = (e) => e.typeId in KIND || e.typeId.startsWith("hh:subject_");
export const kindOf = (e) => (e.typeId in KIND ? KIND[e.typeId] : e.typeId.split("_")[1]);
export function log() { return attempt(() => JSON.parse(String(world.getDynamicProperty("hh:log") ?? "[]")), []) ?? []; }
export function living() { const o = []; for (const d of ["overworld", "nether", "the_end"]) attempt(() => o.push(...world.getDimension(d).getEntities({ families: ["subject"] }))); return o; }

export function experiment(p, target, sap) {
  const dim = target.dimension, kind = kindOf(target), human = kind === "human", job = human ? Number(target.getProperty("hh:job")) : 0, all = living(); if (all.length >= CAP && !target.typeId.startsWith("hh:subject_")) { if (human) { set(target, "out", 600); act(target, "out"); } p.sendMessage(`§cThe Glasshouse can track ${CAP} subjects. Release one first.`); sound(dim, "ui.deny", p.location); return; }
  const was = human ? String(target.getDynamicProperty("hh:name") ?? "") : "", at = target.location, yaw = target.getRotation().y, key = `${kind}_${sap}`, [name, note] = SUBJECT[key]; attempt(() => target.addEffect("slowness", 60, { amplifier: 9, showParticles: false }));
  if (human) { act(target, "change"); }
  // the change plays out over a second and a half around the old body before the new one stands up
  fx(dim, sap === "wildtype" ? "wildtype_magenta" : `${sap}_swirl`, at); if (sap === "wildtype") fx(dim, "wildtype_teal", at); sound(dim, "sap.awaken", at, 0.8);
  later(28, () => {
    if (!alive(target)) return; const where = target.location; fx(dim, `${sap}_burst`, add(where, v3(0, 1, 0))); sound(dim, `sap.${sap}`, where); shake(dim, where, 0.3, 0.3, 10); target.remove();
    const e = dim.spawnEntity("hh:subject_" + key, where); e.setRotation({ x: 0, y: yaw }); if (human) e.setProperty("hh:job", job); const n = Number(world.getDynamicProperty("hh:serial") ?? 0) + 1; world.setDynamicProperty("hh:serial", n); const id = "H-" + String(n).padStart(3, "0");
    e.setDynamicProperty("hh:id", id); e.setDynamicProperty("hh:by", p.id); if (sap === "daylily") e.setDynamicProperty("hh:ends", world.getAbsoluteTime() + LIFE); e.nameTag = `${id} ${name}`; attempt(() => e.getComponent("minecraft:tameable")?.tame(p));
    const L = log(); L.unshift({ id, name, sap, was, day: world.getDay() + 1, by: p.name }); world.setDynamicProperty("hh:log", JSON.stringify(L.slice(0, 24))); if (was) e.setDynamicProperty("hh:name", was); p.sendMessage(`§6${id} ${name}§r${was ? `, once ${was}` : ""}. ${note}`); if (human) { attempt(() => fx(dim, "knock", add(where, v3(0, 1.4, 0)))); push(e, v3(Math.random() - 0.5, 0, Math.random() - 0.5), 0.3, 0.35); } else pose(e, kind === "wolf" ? "wolf.bite" : kind === "skeleton" ? "skel.strike" : `${FORM[sap]}.attack`);
  });
}
export function sedate(e, on) { attempt(() => { e.setProperty("hh:calm", on); e.triggerEvent(on ? "hh:sedate" : "hh:rouse"); }); fx(e.dimension, "treat", mid(e, 1)); }

/** When a Daylily wears off, the person underneath is still there. */
function burnOut(e) { const dim = e.dimension, at = e.location, job = Number(e.getProperty("hh:job")), c = person(dim, at, job), was = e.getDynamicProperty("hh:name"); if (was) { c.setDynamicProperty("hh:name", was); c.nameTag = String(was); } c.setRotation(e.getRotation()); set(c, "out", 700); act(c, "out"); e.remove(); }

const PREY = ["player", "citizen", "adjuster", "subject_stable", "subject_brief"], isA = (e, f) => e.matches({ families: [f] });
/** Scripts cannot read which target a mob has chosen, so this takes the nearest enemy it can see, by the same rules as its own AI. */
function foeOf(e, r = 14) {
  const wild = isA(e, "subject_wild"), enemy = (q) => (wild ? PREY.some((f) => isA(q, f)) && !(q.typeId === "minecraft:player" && ["Creative", "Spectator"].includes(q.getGameMode())) : isA(q, "subject_wild") || (isA(q, "monster") && !isA(q, "subject")));
  return e.dimension.getEntities({ location: e.location, maxDistance: r, excludeFamilies: ["inanimate"] }).filter((q) => q.id !== e.id && enemy(q)).sort((a, b) => dist(a.location, e.location) - dist(b.location, e.location)).find((q) => clear(e.dimension, mid(e, 1.4), mid(q, 1)));
}
/** What each outcome does beyond walking and biting. */
const TRAIT = {
  zombie_daylily(e, t) { if (t % 3 === 0) { fx(e.dimension, "daylily_burst", mid(e, 1.9), {}, true); for (const p of e.dimension.getPlayers({ location: e.location, maxDistance: 5 })) p.addEffect("regeneration", 80, { amplifier: 0, showParticles: false }); for (const c of e.dimension.getEntities({ location: e.location, maxDistance: 5, families: ["citizen"] })) c.addEffect("regeneration", 80, { amplifier: 0, showParticles: false }); } },
  human_perennial(e, t) { const foe = t % 4 === 0 && foeOf(e, 9); if (foe) { pose(e, "oak.slam"); later(10, () => { if (!alive(e) || !alive(foe)) return; const d = norm(sub(foe.location, e.location)); for (let i = 1; i <= 4; i++) later(i * 2, () => { const at = add(e.location, d, i * 1.9); fx(e.dimension, "might_crack", add(at, v3(0, 0.04, 0)), { rad: 1.2 }); fx(e.dimension, "might_rocks", at, { rad: 0.8 }, i > 2); fx(e.dimension, "perennial_burst", add(at, v3(0, 0.4, 0)), {}, true); }); sound(e.dimension, "might.slam", e.location); shake(e.dimension, e.location, 0.5, 0.35, 10); for (const q of around(e.dimension, add(e.location, d, 5), 4, e)) if (!q.matches({ families: ["citizen"] })) { hurt(q, 6, e, "root"); push(q, d, 1, 0.5); } }); } },
  human_wildtype(e, t) { const foe = t % 3 === 0 && foeOf(e); if (!foe || dist(e.location, foe.location) < 3) return; pose(e, "shatter.slash"); const a = mid(e, 1.4), b = mid(foe, 1); later(5, () => { for (let i = 0; i < 4; i++) fx(e.dimension, "wildtype_burst", add(a, mul(sub(b, a), i / 3)), {}, i > 1); sound(e.dimension, "subject.split", a, 1.4); if (alive(foe) && dist(foe.location, sub(b, v3(0, 1, 0))) < 2) { attempt(() => foe.applyDamage(5, { cause: "entityAttack", damagingEntity: e })); push(foe, sub(b, a), 0.8, 0.25); } }); },
  human_daylily(e, t) { const foe = t % 2 === 0 && foeOf(e, 12); fx(e.dimension, "daylily_burst", mid(e, 1.6), {}, true); if (foe && dist(e.location, foe.location) > 3) { const d = norm(sub(foe.location, e.location)), from = mid(e, 1); e.applyImpulse(v3(d.x * 1.3, 0.22, d.z * 1.3)); sound(e.dimension, "flame.light", e.location, 1.2); for (let i = 0; i < 6; i++) later(i, () => alive(e) && fx(e.dimension, "flame_cinders", mid(e, 0.8))); fx(e.dimension, "flame_flash", from); } },
  wolf_daylily(e) { for (const p of e.dimension.getPlayers({ location: e.location, maxDistance: 8 })) p.addEffect("speed", 60, { amplifier: 1, showParticles: false }); },
  wolf_wildtype(e, t) {
    const foe = t % 3 === 0 && foeOf(e); if (!foe) return; const b = foe.getViewDirection(), at = add(foe.location, norm(v3(-b.x, 0, -b.z)), 2); if (!isAir(e.dimension, at) || !isAir(e.dimension, add(at, v3(0, 1, 0)))) return;
    fx(e.dimension, "wildtype_burst", mid(e, 0.6)); if (e.tryTeleport(at, { facingLocation: foe.location, checkForBlocks: true })) { fx(e.dimension, "wildtype_shock", mid(e, 0.6)); sound(e.dimension, "subject.split", e.location, 1.5, 0.7); }
  },
  skeleton_wildtype(e) { if (foeOf(e, 4)) e.addEffect("strength", 40, { amplifier: 0, showParticles: false }); },
};
/** Melee and arrow extras, driven by the hurt event so they always follow a real hit. */
function onHurt({ hurtEntity: h, damageSource: s, damage }) {
  const by = s.damagingEntity; if (by && alive(by) && by.typeId.startsWith("hh:subject_") && alive(h)) {
    const k = by.typeId.slice(11), dim = h.dimension, d = sub(h.location, by.location), at = h.location;
    if (k === "human_perennial") { fx(dim, "might_crack", add(at, v3(0, 0.04, 0)), { rad: 1.8 }); sound(dim, "might.hook", at, 0.8); push(h, d, 2, 0.5); }
    else if (k === "human_wildtype") fx(dim, "wildtype_burst", mid(h, 1));
    else if (k === "human_daylily") { attempt(() => h.setOnFire(3)); fx(dim, "daylily_burst", mid(h, 1), {}, true); }
    else if (k === "zombie_perennial") { fx(dim, "might_crack", add(at, v3(0, 0.04, 0)), { rad: 2.4 }); fx(dim, "might_dust", at, { rad: 2.4 }); sound(dim, "might.slam", at, 1.2, 0.8); shake(dim, at, 0.4, 0.3, 9); push(h, d, 1.8, 0.45); }
    else if (k === "wolf_perennial") { push(h, d, 2, 0.35); fx(dim, "might_dust", at, { rad: 1.4 }, true); }
    else if (k === "skeleton_perennial") { attempt(() => h.addEffect("slowness", 80, { amplifier: 2, showParticles: false })); fx(dim, "perennial_burst", mid(h, 0.8), {}, true); }
    else if (k === "skeleton_daylily") { attempt(() => h.addEffect("levitation", 24, { amplifier: 2, showParticles: false })); fx(dim, "daylily_burst", mid(h, 0.6)); }
  }
  if (alive(h) && h.typeId === "hh:subject_zombie_wildtype" && now() - (h.__shock ?? shocks.get(h.id) ?? -99) > 40) { shocks.set(h.id, now()); const dim = h.dimension, at = mid(h, 1.1); fx(dim, "wildtype_burst", at); sound(dim, "subject.split", at); for (const e of dim.getEntities({ location: h.location, maxDistance: 3.5, excludeFamilies: ["hh_fx", "subject", "inanimate"] })) if (e.id !== h.id) { line(dim, "volt_seg", at, mid(e, 1), { w: 0.6 }); fx(dim, "wildtype_shock", mid(e, 1)); attempt(() => e.applyDamage(3)); push(e, sub(e.location, h.location), 1.1, 0.3); } }
}
const shocks = new Map();
export function initSubjects() {
  world.afterEvents.entityHurt.subscribe((ev) => attempt(() => onHurt(ev)));
  world.afterEvents.entityRemove.subscribe(({ removedEntityId: id }) => shocks.delete(id));
  let t = 0; system.runInterval(() => {
    t++; for (const e of living()) attempt(() => {
      const ends = Number(e.getDynamicProperty("hh:ends") ?? 0), k = e.typeId.slice(11);
      if (ends && world.getAbsoluteTime() >= ends) { fx(e.dimension, "daylily_wilt", mid(e, 0.8)); sound(e.dimension, "sap.wilt", e.location); if (k === "zombie_daylily") pose(e, "bloomed.wither"); e.setDynamicProperty("hh:ends", undefined); e.triggerEvent("hh:sedate"); return later(26, () => alive(e) && (k === "human_daylily" ? burnOut(e) : e.remove())); }
      if (!e.getProperty("hh:calm")) TRAIT[k]?.(e, t);
    });
  }, 30);
}

// Laboratory subjects: any zombie, wolf or skeleton can be grafted, and each sap takes it somewhere different.
import { system, world } from "@minecraft/server";
import { add, alive, around, attempt, clamp, dist, fx, hurt, later, line, mid, mul, norm, now, pick, pose, push, shake, sound, sub, v3, clear, isAir } from "./lib.js";

const KIND = { "minecraft:zombie": "zombie", "minecraft:husk": "zombie", "minecraft:drowned": "zombie", "minecraft:zombie_villager_v2": "zombie", "minecraft:wolf": "wolf", "minecraft:skeleton": "skeleton", "minecraft:stray": "skeleton", "minecraft:bogged": "skeleton" };
export const SUBJECT = {
  zombie_perennial: ["Rootbound", "Bark over muscle. Slow, loyal, breaks the ground when it lands a blow."],
  zombie_wildtype: ["Marrow Split", "Two heads that disagree. The crystal arm throws a shock when it is hurt."],
  zombie_daylily: ["Bloomed", "Gentle. Its pollen heals whoever stands close."],
  wolf_perennial: ["Antlered", "Charges with its head down and knocks targets flat."],
  wolf_wildtype: ["Two-Tail", "Is somewhere else before you swing."],
  wolf_daylily: ["Petal Hound", "Runs with you, and makes you faster."],
  skeleton_perennial: ["Resin Archer", "Shoots amber. What it hits, sticks."],
  skeleton_wildtype: ["Four-Hand", "Four hands, no patience."],
  skeleton_daylily: ["Garland", "Lifts trouble off its feet."],
};
const CAP = 12, LIFE = 4 * 60 * 20;
export const canGraft = (e) => e.typeId in KIND || e.typeId.startsWith("hh:subject_");
export const kindOf = (e) => (e.typeId in KIND ? KIND[e.typeId] : e.typeId.split("_")[1]);
export function log() { return attempt(() => JSON.parse(String(world.getDynamicProperty("hh:log") ?? "[]")), []) ?? []; }
export function living() { const o = []; for (const d of ["overworld", "nether", "the_end"]) attempt(() => o.push(...world.getDimension(d).getEntities({ families: ["subject"] }))); return o; }

export function experiment(p, target, sap) {
  const dim = target.dimension, kind = kindOf(target), all = living(); if (all.length >= CAP && !target.typeId.startsWith("hh:")) { p.sendMessage(`§cThe Glasshouse can track ${CAP} subjects. Release one first.`); sound(dim, "ui.deny", p.location); return; }
  const at = target.location, yaw = target.getRotation().y, key = `${kind}_${sap}`, [name, note] = SUBJECT[key]; attempt(() => target.addEffect("slowness", 60, { amplifier: 9, showParticles: false }));
  // the change plays out over a second and a half around the old body before the new one stands up
  fx(dim, sap === "wildtype" ? "wildtype_magenta" : `${sap}_swirl`, at); if (sap === "wildtype") fx(dim, "wildtype_teal", at); sound(dim, "sap.awaken", at, 0.8);
  later(28, () => {
    if (!alive(target)) return; const where = target.location; fx(dim, `${sap}_burst`, add(where, v3(0, 1, 0))); sound(dim, `sap.${sap}`, where); shake(dim, where, 0.3, 0.3, 10); target.remove();
    const e = dim.spawnEntity("hh:subject_" + key, where); e.setRotation({ x: 0, y: yaw }); const n = Number(world.getDynamicProperty("hh:serial") ?? 0) + 1; world.setDynamicProperty("hh:serial", n); const id = "H-" + String(n).padStart(3, "0");
    e.setDynamicProperty("hh:id", id); e.setDynamicProperty("hh:by", p.id); if (sap === "daylily") e.setDynamicProperty("hh:ends", world.getAbsoluteTime() + LIFE); e.nameTag = `${id} ${name}`; attempt(() => e.getComponent("minecraft:tameable")?.tame(p));
    const L = log(); L.unshift({ id, name, sap, day: world.getDay() + 1, by: p.name }); world.setDynamicProperty("hh:log", JSON.stringify(L.slice(0, 24))); p.sendMessage(`§6${id} ${name}§r. ${note}`); pose(e, { zombie: { perennial: "rootbound", wildtype: "split", daylily: "bloomed" }[sap] + ".attack", wolf: "wolf.bite", skeleton: "skel.strike" }[kind]);
  });
}
export function sedate(e, on) { attempt(() => { e.setProperty("hh:calm", on); e.triggerEvent(on ? "hh:sedate" : "hh:rouse"); }); fx(e.dimension, "treat", mid(e, 1)); }

/** What each outcome does beyond walking and biting. */
const TRAIT = {
  zombie_daylily(e, t) { if (t % 3 === 0) { fx(e.dimension, "daylily_burst", mid(e, 1.9), {}, true); for (const p of e.dimension.getPlayers({ location: e.location, maxDistance: 5 })) p.addEffect("regeneration", 80, { amplifier: 0, showParticles: false }); for (const c of e.dimension.getEntities({ location: e.location, maxDistance: 5, families: ["citizen"] })) c.addEffect("regeneration", 80, { amplifier: 0, showParticles: false }); } },
  wolf_daylily(e) { for (const p of e.dimension.getPlayers({ location: e.location, maxDistance: 8 })) p.addEffect("speed", 60, { amplifier: 1, showParticles: false }); },
  wolf_wildtype(e, t) {
    const foe = attempt(() => e.target); if (!foe || !alive(foe) || t % 3) return; const d = dist(e.location, foe.location); if (d > 14) return; const b = foe.getViewDirection(), at = add(foe.location, norm(v3(-b.x, 0, -b.z)), 2); if (!isAir(e.dimension, at) || !isAir(e.dimension, add(at, v3(0, 1, 0)))) return;
    fx(e.dimension, "wildtype_burst", mid(e, 0.6)); if (e.tryTeleport(at, { facingLocation: foe.location, checkForBlocks: true })) { fx(e.dimension, "circuit_flash", mid(e, 0.6)); sound(e.dimension, "subject.split", e.location, 1.5, 0.7); }
  },
  skeleton_wildtype(e) { const foe = attempt(() => e.target); if (foe && alive(foe) && dist(e.location, foe.location) < 3) e.addEffect("strength", 40, { amplifier: 0, showParticles: false }); },
};
/** Melee and arrow extras, driven by the hurt event so they always follow a real hit. */
function onHurt({ hurtEntity: h, damageSource: s, damage }) {
  const by = s.damagingEntity; if (by && alive(by) && by.typeId.startsWith("hh:subject_") && alive(h)) {
    const k = by.typeId.slice(11), dim = h.dimension, d = sub(h.location, by.location), at = h.location;
    if (k === "zombie_perennial") { fx(dim, "pile_crack", add(at, v3(0, 0.04, 0)), { rad: 2.4 }); fx(dim, "pile_dust", at, { rad: 2.4 }); sound(dim, "pile.slam", at, 1.2, 0.8); shake(dim, at, 0.4, 0.3, 9); push(h, d, 1.8, 0.45); }
    else if (k === "wolf_perennial") { push(h, d, 2, 0.35); fx(dim, "pile_dust", at, { rad: 1.4 }, true); }
    else if (k === "skeleton_perennial") { attempt(() => h.addEffect("slowness", 80, { amplifier: 2, showParticles: false })); fx(dim, "perennial_burst", mid(h, 0.8), {}, true); }
    else if (k === "skeleton_daylily") { attempt(() => h.addEffect("levitation", 24, { amplifier: 2, showParticles: false })); fx(dim, "daylily_burst", mid(h, 0.6)); }
  }
  if (alive(h) && h.typeId === "hh:subject_zombie_wildtype" && now() - (h.__shock ?? shocks.get(h.id) ?? -99) > 40) { shocks.set(h.id, now()); const dim = h.dimension, at = mid(h, 1.1); fx(dim, "wildtype_burst", at); sound(dim, "subject.split", at); for (const e of dim.getEntities({ location: h.location, maxDistance: 3.5, excludeFamilies: ["hh_fx", "subject", "inanimate"] })) if (e.id !== h.id) { line(dim, "circuit_arc", at, mid(e, 1), { w: 0.8 }); attempt(() => e.applyDamage(3)); push(e, sub(e.location, h.location), 1.1, 0.3); } }
}
const shocks = new Map();
export function initSubjects() {
  world.afterEvents.entityHurt.subscribe((ev) => attempt(() => onHurt(ev)));
  world.afterEvents.entityRemove.subscribe(({ removedEntityId: id }) => shocks.delete(id));
  let t = 0; system.runInterval(() => {
    t++; for (const e of living()) attempt(() => {
      const ends = Number(e.getDynamicProperty("hh:ends") ?? 0), k = e.typeId.slice(11);
      if (ends && world.getAbsoluteTime() >= ends) { fx(e.dimension, "daylily_wilt", mid(e, 0.8)); sound(e.dimension, "sap.wilt", e.location); if (k === "zombie_daylily") pose(e, "bloomed.wither"); e.setDynamicProperty("hh:ends", undefined); e.triggerEvent("hh:sedate"); return later(26, () => alive(e) && e.remove()); }
      if (!e.getProperty("hh:calm")) TRAIT[k]?.(e, t);
    });
  }, 30);
}

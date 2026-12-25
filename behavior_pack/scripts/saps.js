// The three saps: uncork, inject, awaken. Aimed at an animal, the same dose becomes an experiment.
import { system, world, InputPermissionCategory, InputButton, ButtonState, EasingType, EquipmentSlot, ItemLockMode } from "@minecraft/server";
import { add, aim, attempt, ding, fx, give, has, holding, later, mid, mul, norm, now, pick, pose, shake, sound, take, title, v3, alive } from "./lib.js";
import { POWERS, hudPart, meter, reset, st } from "./powers/index.js";
import { experiment, canGraft } from "./subjects.js";

export const SAPS = { perennial: { name: "Perennial", rgb: [1, 0.65, 0.18], line: "It means to stay." }, wildtype: { name: "Wildtype", rgb: [1, 0.29, 0.67], line: "It has its own ideas." }, daylily: { name: "Daylily", rgb: [1, 0.5, 0.4], line: "Four minutes. Go." } };
const DAYLILY = 4 * 60 * 20;
export const MUTATIONS = {
  spring: { name: "Spring heels", good: true, text: "Higher jumps", fx: [["jump_boost", 1]] },
  hide: { name: "Bark hide", good: true, text: "Tougher skin", fx: [["resistance", 0]] },
  eyes: { name: "Lamp eyes", good: true, text: "Sees in the dark", fx: [["night_vision", 0]] },
  quick: { name: "Quick blood", good: true, text: "Always a little faster", fx: [["speed", 0]] },
  lead: { name: "Lead soles", good: false, text: "Slower on your feet", fx: [["slowness", 0]] },
  hunger: { name: "Furnace gut", good: false, text: "Hungry all the time", fx: [["hunger", 0]] },
};
export function record(p) { return attempt(() => JSON.parse(String(p.getDynamicProperty("hh:graft") ?? "{}")), {}) ?? {}; }
const save = (p, r) => p.setDynamicProperty("hh:graft", JSON.stringify(r));
const vars = (sap) => { const [r, g, b] = SAPS[sap].rgb; return { r, g, b }; };

export function startSap(p, sap) {
  const s = st(p); if (s.scene) return; const target = aim(p, 5, 0.9); s.dose = { sap, target: target && canGraft(target) ? target : null }; sound(p.dimension, "sap.uncork", p.location);
  if (!s.dose.target) { pose(p, "player.inject"); fx(p.dimension, "heartbeat", mid(p, 1.2), vars(sap)); } else { pose(p, "player.circuit_tag"); ding(p, "ui.select"); }
}
export function finishSap(p, sap) {
  const s = st(p), d = s.dose; s.dose = null; if (s.scene) return; const creative = attempt(() => p.getGameMode() === "Creative", false); if (!creative) take(p, sap);
  sound(p.dimension, "sap.inject", p.location);
  if (d?.target && alive(d.target)) { fx(p.dimension, "inject_pop", mid(d.target, 0.9), vars(sap)); return experiment(p, d.target, sap); }
  fx(p.dimension, "inject_pop", mid(p, 1.1), vars(sap)); inject(p, sap);
}
export function inject(p, sap, forced) {
  const r = record(p), owned = r.powers ?? []; let id, mutation;
  if (sap === "daylily") { const free = Object.keys(POWERS).filter((k) => !owned.includes(k)); id = forced ?? pick(free.length ? free : Object.keys(POWERS)); }
  else { const free = Object.keys(POWERS).filter((k) => !owned.includes(k)); id = forced ?? pick(free.length ? free : Object.keys(POWERS)); }
  if (sap === "wildtype") mutation = pick(Object.keys(MUTATIONS).filter((m) => m !== r.mutation));
  const first = !r.seen; awaken(p, sap, id, mutation, first).then(() => settle(p, sap, id, mutation));
  return id;
}
function settle(p, sap, id, mutation) {
  if (!alive(p)) return; const r = record(p), s = st(p); r.seen = true;
  if (sap === "daylily") {
    r.doses = (r.lastDose && world.getAbsoluteTime() - r.lastDose < 12000 ? r.doses ?? 0 : 0) + 1; r.lastDose = world.getAbsoluteTime();
    if (s.brief && s.brief.id !== id) drop(p, s.brief.id); s.brief = { id, until: now() + DAYLILY, doses: r.doses }; r.brief = id;
  } else {
    r.powers = [...(r.powers ?? []).filter((k) => k !== id), id];
    // A body holds two permanent grafts. A third pushes out the oldest.
    while (r.powers.length > 2) { const old = r.powers.shift(); drop(p, old); p.sendMessage(`§7${POWERS[old].name} fades to make room.`); }
    if (mutation) { if (r.mutation) for (const [e] of MUTATIONS[r.mutation].fx) attempt(() => p.removeEffect(e)); r.mutation = mutation; }
  }
  save(p, r); if (!has(p, id)) give(p, id, { keep: true, lore: ["§r§7" + POWERS[id].hint] });
  const m = mutation && MUTATIONS[mutation]; p.sendMessage(`§6${SAPS[sap].name}§r: you have §6${POWERS[id].name}§r${sap === "daylily" ? " for four minutes" : ""}. §7${POWERS[id].hint}`); if (m) p.sendMessage(`${m.good ? "§a" : "§c"}${m.name}§r: ${m.text}.`);
}
const drop = (p, id) => { const r = record(p); if (!(r.powers ?? []).includes(id)) take(p, id, 64); };

/** The awakening: about six seconds, four shots, and any sneak press ends it. */
export async function awaken(p, sap, id, mutation, full) {
  const s = st(p), dim = p.dimension, V = vars(sap); s.scene = { skip: false }; const scene = s.scene, start = now(); const wait = (t) => new Promise((ok) => { const end = now() + t; const h = system.runInterval(() => { if (!alive(p) || scene.skip || now() >= end) { system.clearRun(h); ok(); } }, 1); });
  const watch = system.runInterval(() => { if (!alive(p)) return system.clearRun(watch); if (now() - start > 10 && (p.isSneaking || attempt(() => p.inputInfo.getButtonState(InputButton.Sneak) === ButtonState.Pressed, false))) scene.skip = true; }, 1);
  const yaw = (p.getRotation().y * Math.PI) / 180, f = v3(-Math.sin(yaw), 0, Math.cos(yaw)), side = v3(-f.z, 0, f.x), c = () => mid(p, 1.2);
  const shot = (at, t, ease = EasingType.InOutSine) => attempt(() => p.camera.setCamera("minecraft:free", { location: at, facingEntity: p, ...(t ? { easeOptions: { easeTime: t, easeType: ease } } : {}) }));
  const room = (d) => { const h = attempt(() => dim.getBlockFromRay(c(), norm(d), { maxDistance: 4.6, includePassableBlocks: false })); return h ? Math.max(1.4, Math.hypot(h.block.location.x + 0.5 - p.location.x, h.block.location.z + 0.5 - p.location.z) - 1) : 3.8; };
  try {
    attempt(() => p.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, false)); attempt(() => p.onScreenDisplay.setHudVisibility(0, [1, 2, 3, 4, 5, 6, 8, 9])); attempt(() => p.addEffect("resistance", 160, { amplifier: 4, showParticles: false }));
    if (full) p.sendMessage("§7Sneak to skip.");
    // 1: close on the arm, one heartbeat
    pose(p, "player.inject"); shot(add(add(c(), f, Math.min(1.7, room(f))), side, 0.9)); ding(p, "sap.heartbeat"); fx(dim, "heartbeat", c(), V); await wait(full ? 26 : 10);
    // 2: the sap takes hold; the camera falls back in a slow arc
    const far = Math.min(4.2, room(add(f, side, 0.6))); shot(add(add(add(c(), f, far), side, far * 0.6), v3(0, 0.5, 0)), full ? 2 : 0.8); pose(p, "player.awaken"); sound(dim, "sap.awaken", p.location); ding(p, "sap.heartbeat", 1.25);
    fx(dim, sap === "wildtype" ? "wildtype_magenta" : `${sap}_swirl`, p.location); if (sap === "wildtype") fx(dim, "wildtype_teal", p.location); await wait(full ? 42 : 26);
    // 3: burst, seen from below
    shot(add(add(p.location, f, Math.min(3.2, far)), v3(0, 0.35, 0)), 0.35, EasingType.OutCubic); sound(dim, `sap.${sap}`, p.location); fx(dim, `${sap}_burst`, c()); if (sap === "perennial") fx(dim, "perennial_halo", add(p.location, v3(0, 2.4, 0))); shake(dim, p.location, 0.5, 0.5, 8);
    title(p, `§6${POWERS[id].name.toUpperCase()}`, mutation ? `${SAPS[sap].line}  ${MUTATIONS[mutation].good ? "§a" : "§c"}${MUTATIONS[mutation].name}` : SAPS[sap].line, 45); ding(p, "ui.title"); await wait(full ? 34 : 20);
    // 4: over the shoulder and home
    if (full && !scene.skip) { shot(add(add(c(), f, -Math.min(2.4, room(mul(f, -1)))), v3(0, 0.5, 0)), 0.7); await wait(16); }
  } finally {
    system.clearRun(watch); if (alive(p)) { attempt(() => p.camera.clear()); attempt(() => p.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, true)); attempt(() => p.onScreenDisplay.resetHudElementsVisibility()); attempt(() => p.onScreenDisplay.setHudVisibility(1)); } s.scene = null;
  }
  return scene.skip;
}
function wilt(p, s) {
  const { id, doses } = s.brief; s.brief = null; const r = record(p); delete r.brief; save(p, r); drop(p, id); pose(p, "player.wilt"); fx(p.dimension, "daylily_wilt", mid(p, 1)); sound(p.dimension, "sap.wilt", p.location); p.sendMessage(`§7${POWERS[id].name} wilts.`);
  // Repeat doses inside ten minutes bring Wilt, longer each time.
  if (doses > 1) { const t = Math.min(1200, 200 * doses); attempt(() => p.addEffect("weakness", t, { amplifier: 0 })); attempt(() => p.addEffect("slowness", t, { amplifier: 0 })); p.sendMessage(`§cWilt§r: dose ${doses} in a row. Rest before the next.`); }
}
export function clearGrafts(p) { const r = record(p); for (const k of Object.keys(POWERS)) take(p, k, 64); if (r.mutation) for (const [e] of MUTATIONS[r.mutation].fx) attempt(() => p.removeEffect(e)); save(p, { seen: r.seen }); reset(p.id); }

export function initSaps() {
  const sapOf = (t) => (t?.startsWith("hh:") && t.slice(3) in SAPS ? t.slice(3) : null);
  world.afterEvents.itemStartUse.subscribe(({ source, itemStack }) => { const k = sapOf(itemStack.typeId); if (k) startSap(source, k); });
  world.afterEvents.itemCompleteUse.subscribe(({ source, itemStack }) => { const k = sapOf(itemStack.typeId); if (k) finishSap(source, k); });
  world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => { if (!initialSpawn) return; const r = record(player); if (r.brief) { drop(player, r.brief); delete r.brief; save(player, r); } attempt(() => player.camera.clear()); attempt(() => player.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, true)); });
  system.runInterval(() => { for (const p of world.getAllPlayers()) attempt(() => { const s = st(p), b = s.brief; if (b && now() >= b.until) wilt(p, s); else if (b && b.until - now() < 200 && now() % 40 < 20) fx(p.dimension, "daylily_wilt", mid(p, 1), {}, true); const m = MUTATIONS[record(p).mutation]; if (m) for (const [e, a] of m.fx) p.addEffect(e, e === "night_vision" ? 400 : 60, { amplifier: a, showParticles: false }); }); }, 20);
  hudPart((p) => { const b = st(p).brief; return b ? `${String.fromCharCode(0xe307)} ${meter(5, Math.max(0, (b.until - now()) / DAYLILY))} §7${Math.ceil((b.until - now()) / 20)}s§r` : ""; });
}

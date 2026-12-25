// Turns one item button into three inputs (tap, hold, sneak) so every power works with a thumb; runs energy, cooldowns and the HUD.
import { system, world, ItemStack, EntityDamageCause } from "@minecraft/server";
import { alive, attempt, ding, forget, fx, holding, later, mid, now, onHit, pose, prefs, sound, sub, push } from "../lib.js";
import { heat, nova } from "./beams.js";
import { flame, frost, volt } from "./elements.js";
import { air, mend, might, speed, steel } from "./body.js";
import { sense, sonic, tele, veil, ward } from "./mind.js";
import { grav, morph, phase, rift, twin } from "./space.js";
import { fists } from "./fists.js";

/** Order sets the HUD icon and the gallery order. */
export const POWERS = { heat, speed, might, tele, volt, air, veil, sonic, ward, nova, steel, mend, phase, morph, sense, grav, twin, frost, flame, rift };
Object.keys(POWERS).forEach((k, i) => { POWERS[k].icon = i; POWERS[k].id = k; });
/** Everything the item button can drive: the twenty powers, and bare hands. */
/** @type {Record<string, any>} */
export const MOVES = { ...POWERS, fists }; fists.icon = 28; fists.id = "fists";
export const RARITY = { common: { name: "Common", col: "§f", odds: 50 }, rare: { name: "Rare", col: "§b", odds: 30 }, epic: { name: "Epic", col: "§d", odds: 16 }, legendary: { name: "Legendary", col: "§6", odds: 4 } };
export const hint = (P) => `Tap: ${P.tip[0]}  Hold: ${P.tip[1]}  Sneak: ${P.tip[2]}`;
const TAP = 5, REGEN = 0.6;                       // a press shorter than TAP ticks is a tap; energy per tick
const state = new Map();
export function st(p) { let s = state.get(p.id); if (!s) { s = { en: 100, cd: {}, max: {} }; state.set(p.id, s); } return s; }
export const reset = (id) => { const s = state.get(id); if (s) { tele.drop(s); if (alive(s.dome)) attempt(() => s.dome.triggerEvent("hh:leave")); for (const e of s.twins ?? []) if (alive(e)) attempt(() => e.triggerEvent("hh:leave")); } state.delete(id); forget(id); };
/** Listeners that want to know a power was used in public. */
const seen = []; export const onPower = (fn) => seen.push(fn);
const tell = (p, id, how) => { for (const f of seen) attempt(() => f(p, id, how)); };
export const powerOf = (type) => (type?.startsWith("hh:") ? type.slice(3).split("_")[0] : "");
/** Whether a player may use a power: owned, borrowed or on loan from the test yard. */
let allowed = (p, id) => true; export const setAllowed = (fn) => { allowed = fn; };
/** Rules that change what a power costs: mutations and mastery. Each returns {cost, cool, regen} factors. */
const rules = []; export const onPay = (fn) => rules.push(fn);
const factor = (p, k, id) => rules.reduce((a, f) => a * (attempt(() => f(p, id)?.[k]) ?? 1), 1);
/** Spends energy and starts the cooldown, or says why not. */
function pay(p, s, id, how) {
  const P = MOVES[id], c = (P.cost[how] ?? 0) * factor(p, "cost", id), k = id + how; if ((s.cd[k] ?? 0) > now() || (how === "tap" && (s.lock ?? 0) > now())) return false;
  if (s.en < c && !s.free) { s.empty = now() + 14; if (now() - (s.denied ?? -99) > 10) { ding(p, "ui.deny", 1, 0.6); s.denied = now(); } return false; }
  if (!s.free) s.en -= c; if (P.cd[how]) { const w = Math.round(P.cd[how] * factor(p, "cool", id)); s.cd[k] = now() + w; s.max[k] = w; } s.used = now(); return true;
}
export function press(p, id) {
  const s = st(p), P = MOVES[id]; if (!P || s.held || s.scene || !allowed(p, id)) return;
  if (p.isSneaking) { if (pay(p, s, id, "sneak")) { P.sneak(p, s); tell(p, id, "sneak"); } return; }
  s.held = { id, at: now(), on: false };
}
export function release(p) {
  const s = st(p), h = s.held; if (!h) return; s.held = null; const P = MOVES[h.id], t = now() - h.at;
  if (h.on) P.end(p, s, t - TAP); else if (!h.dead && pay(p, s, h.id, "tap")) { P.tap(p, s); tell(p, h.id, "tap"); }
}
function frame(p, T) {
  const s = state.get(p.id); if (!s) return; const id = powerOf(holding(p)), h = s.held; if (now() - (s.used ?? -99) > 12 || !h?.on) s.en = Math.min(100, s.en + REGEN * (s.regen ?? 1)); if (T % 20 === 0) s.regen = factor(p, "regen");
  if (h) {
    const P = MOVES[h.id], t = now() - h.at;
    if (id !== h.id || s.scene) { s.held = null; if (h.on) P.end(p, s, t - TAP); }
    else if (!h.dead) {
      if (!h.on && t >= TAP) { if (!pay(p, s, h.id, "start") || P.start(p, s) === false) h.dead = true; else { h.on = true; tell(p, h.id, "hold"); } }
      if (h.on) { if (!s.free) { s.en -= P.cost.hold; s.used = now(); } if (s.en <= 0) { s.en = 0; s.empty = now() + 20; ding(p, "ui.deny", 0.9, 0.6); P.end(p, s, t - TAP); h.on = false; h.dead = true; } else if (P.hold(p, s, t - TAP) === false) { h.on = false; h.dead = true; } }
    }
  }
  for (const k of LIVE) attempt(() => MOVES[k].tick(p, s)); if (MOVES[id]?.passive && !s.scene && allowed(p, id)) attempt(() => MOVES[id].passive(p, T));
}
const LIVE = Object.keys(MOVES).filter((k) => MOVES[k].tick && MOVES[k].tick.length);

// ---- HUD: private-use glyphs from font/glyph_E3.png ---------------------------------------------------------------
const G = (i) => String.fromCharCode(0xe300 + i);
export const ICON = { perennial: 20, wildtype: 21, daylily: 22, permit: 23, casebook: 24, star: 25, heart: 26, badge: 27, fists: 28, mission: 29, target: 30, off: 31 };
export const glyph = (n) => G(typeof n === "number" ? n : ICON[n]);
/** Bars: 0 energy, 1 energy empty, 2 serum, 3 health of a target, 4 cooldown. */
export function meter(row, v, cells = 6) { let o = G(16 * (row + 2) + 5); const fill = Math.round(Math.max(0, Math.min(1, v)) * cells * 4); for (let i = 0; i < cells; i++) o += G(16 * (row + 2) + Math.max(0, Math.min(4, fill - i * 4))); return o + G(16 * (row + 2) + 6); }
const pip = (s, k) => { const left = (s.cd[k] ?? 0) - now(); if (left <= 0) return G(120); return G(121 + Math.min(2, Math.floor((left / (s.max[k] || 1)) * 3))); };
const extra = []; export const hudPart = (fn) => extra.push(fn);
function hud(p) {
  const s = st(p); if (!prefs(p).hud || s.scene) return; const id = powerOf(holding(p)), P = MOVES[id], o = [];
  if (P) { const low = (s.empty ?? 0) > now(); o.push(`${G(P.icon)} ${meter(low ? 1 : 0, s.en / 100)} ${pip(s, id + "tap")}${pip(s, id + "sneak")}`); if (s.hintFor !== id) { s.hintFor = id; s.hintAt = now(); } if (now() - s.hintAt < 90) o.push(`§f${P.name}§7  ${hint(P)}§r`); } else s.hintFor = null;
  for (const f of extra) { const l = attempt(() => f(p)); if (l) o.push(l); }
  if (o.length) p.onScreenDisplay.setActionBar(o.join("\n")); else if (s.drew) p.onScreenDisplay.setActionBar(" "); s.drew = o.length > 0;
}

/** Shapeshifting swaps the item in hand, so the wearable form is drawn by the item itself. */
function formSwap(p, f) { const inv = p.getComponent("minecraft:inventory")?.container; if (!inv) return; for (let i = 0; i < inv.size; i++) { const it = inv.getItem(i); if (!it || powerOf(it.typeId) !== "morph") continue; const n = new ItemStack("hh:morph" + (f ? "_" + f : ""), 1); n.keepOnDeath = true; inv.setItem(i, n); } }
export function initPowers() {
  world.afterEvents.itemStartUse.subscribe(({ source, itemStack }) => press(source, powerOf(itemStack.typeId)));
  world.afterEvents.itemStopUse.subscribe(({ source }) => release(source));
  world.afterEvents.itemReleaseUse.subscribe(({ source }) => release(source));
  // Hitting with a fist power in hand counts as a tap: on a phone that is a tap on the target.
  world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p }) => { if (p.typeId !== "minecraft:player") return; const id = powerOf(holding(p)), s = st(p); if (MOVES[id] && !p.isSneaking && !s.held && !s.scene && allowed(p, id) && pay(p, s, id, "tap")) { MOVES[id].tap(p, s); tell(p, id, "tap"); } });
  world.beforeEvents.entityHurt.subscribe((ev) => {
    const e = ev.hurtEntity; if (e.typeId === "hh:dummy") { ev.cancel = true; return; } if (e.typeId !== "minecraft:player") return; const s = state.get(e.id); if (!s) return;
    if (ev.damageSource.cause === EntityDamageCause.fall && (s.air || s.dive || s.soft > now())) { ev.cancel = true; return; }
    const by = ev.damageSource.damagingEntity; if (s.block !== undefined && s.block !== null && by) { const r = fists.blocked(e, s, ev.damage, by); if (r <= 0) ev.cancel = true; else ev.damage = r; }
    else if (s.guard) { s.soaked = Math.min(20, s.soaked + ev.damage); ev.cancel = true; system.run(() => { if (alive(e)) { fx(e.dimension, "ward_ripple", mid(e, 1.1), by && alive(by) ? { dx: 0, dy: 0, dz: 1 } : { dx: 0, dy: 1, dz: 0 }); fx(e.dimension, "ward_spark", mid(e, 1)); sound(e.dimension, "ward.hit", e.location); } }); }
    else if (s.ghost || s.roll > now()) ev.cancel = true; else if (s.dodge && by) { ev.cancel = true; system.run(() => { if (!alive(e)) return; pose(e, "player.sense_dodge"); fx(e.dimension, "sense_slow", mid(e, 1.1)); fx(e.dimension, "sense_shards", mid(e, 1.2)); sound(e.dimension, "sense.strike", e.location, 1.5, 0.6); }); }
    else if (s.iron && by) system.run(() => { if (!alive(e)) return; fx(e.dimension, "steel_clang", mid(e, 1.1)); fx(e.dimension, "steel_sparks", mid(e, 1.1), { dx: 0, dy: 0.4, dz: 0 }); sound(e.dimension, "steel.clang", e.location, 1.3, 0.7); if (alive(by)) push(by, sub(by.location, e.location), 1.2, 0.2); });
  });
  onHit((target, amount) => { if (target.typeId === "hh:double") return false; if (target.typeId !== "hh:dummy") return; dummyHit(target, amount); return false; });
  world.afterEvents.playerSpawn.subscribe(({ player }) => { attempt(() => { const s = st(player); s.held = null; s.guard = s.ghost = s.dodge = s.iron = false; s.block = null; s.en = 100; formSwap(player, null); s.form = null; }); });
  system.runInterval(() => { const T = now(); for (const p of world.getAllPlayers()) { const s = st(p); s.formSwap ??= (f) => formSwap(p, f); attempt(() => frame(p, T)); if (T % 3 === 0) attempt(() => hud(p)); } }, 1);
}
const totals = new Map();
function dummyHit(e, n) {
  pose(e, "dummy.hit"); sound(e.dimension, "city.dummy", e.location, 0.9 + Math.random() * 0.2); const t = totals.get(e.id) ?? { sum: 0, at: 0, hits: 0 }; if (now() - t.at > 60) { t.sum = 0; t.hits = 0; } t.sum += n; t.hits++; t.at = now(); totals.set(e.id, t);
  e.nameTag = `§6${Math.round(n)}§r  §7${Math.round(t.sum)} in ${t.hits}`; later(70, () => { if (alive(e) && now() - t.at >= 60) e.nameTag = ""; });
}

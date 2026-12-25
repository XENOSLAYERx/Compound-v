// Turns one item-use button into three inputs (tap, hold, sneak) so every power works with a thumb, and draws the HUD.
import { system, world, EntityDamageCause } from "@minecraft/server";
import { alive, attempt, forget, holding, later, now, prefs, onHit, fx, mid, sound, pose } from "../lib.js";
import { kiln, coolSlag } from "./kiln.js";
import { express } from "./express.js";
import { mooring } from "./mooring.js";
import { circuit } from "./circuit.js";
import { piledriver } from "./piledriver.js";

export const POWERS = { kiln, express, mooring, circuit, piledriver };
const TAP = 5;                       // ticks: a press shorter than this is a tap
const state = new Map();
export function st(p) {
  let s = state.get(p.id);
  if (!s) { s = { later: (t, fn) => later(t, fn) }; state.set(p.id, s); }
  return s;
}
export const reset = (id) => { const s = state.get(id); if (s?.line) attempt(() => mooring.free(s)); state.delete(id); forget(id); };
/** Listeners that want to know a power was used in public. */
const seen = []; export const onPower = (fn) => seen.push(fn);
const tell = (p, id, how) => { for (const f of seen) attempt(() => f(p, id, how)); };
const powerOf = (type) => (type?.startsWith("hh:") ? type.slice(3) : "");

export function press(p, id) {
  const s = st(p), P = POWERS[id]; if (!P || s.held) return;
  if (p.isSneaking) { P.sneak(p, s); tell(p, id, "sneak"); s.eat = now(); return; }
  s.held = { id, at: now(), on: false };
}
export function release(p) {
  const s = st(p), h = s.held; if (!h) return; s.held = null; const P = POWERS[h.id], t = now() - h.at;
  if (!h.on) { if (!h.dead) { P.tap(p, s); tell(p, h.id, "tap"); } } else P.end(p, s, t - TAP);
}
function frame(p) {
  const s = state.get(p.id); if (!s) return; const id = powerOf(holding(p)), h = s.held;
  if (h) {
    if (id !== h.id) { s.held = null; if (h.on) POWERS[h.id].end(p, s, now() - h.at - TAP); }
    else { const t = now() - h.at; if (!h.on && !h.dead && t >= TAP) { h.on = true; if (POWERS[id].start(p, s) === false) { h.on = false; h.dead = true; } else tell(p, id, "hold"); } if (h.on && POWERS[id].hold(p, s, t - TAP) === false) { h.on = false; h.dead = true; } }
  }
  for (const k in POWERS) if (k === id || (k === "kiln" && s.heat) || (k === "piledriver" && s.air) || (k === "express" && s.mom)) POWERS[k].tick(p, s);
}

// ---- HUD: private-use glyphs from font/glyph_E3.png ---------------------------------------------------------------
const G = (i) => String.fromCharCode(0xe300 + i);
export function meter(row, v, cells = 6) { let o = G(16 * (row + 1) + 5); const fill = Math.round(v * cells * 4); for (let i = 0; i < cells; i++) o += G(16 * (row + 1) + Math.max(0, Math.min(4, fill - i * 4))); return o + G(16 * (row + 1) + 6); }
export const pips = (n, m, gold) => Array.from({ length: m }, (_, i) => G((gold ? 114 : 112) + (i < n ? 0 : 1))).join("");
const extra = []; export const hudPart = (fn) => extra.push(fn);
function hud(p) {
  if (!prefs(p).hud) return; const id = powerOf(holding(p)), P = POWERS[id], s = st(p); let o = [];
  if (P) { let l = `${G(P.icon)} ${meter(P.icon, P.bar(s))}`; if (P.pips) l += " " + pips(...P.pips(s), id === "piledriver"); const n = P.note(s); o.push(l + (n ? ` ${n}§r` : "")); if (now() - (s.shown?.[id] ?? -9999) < 160) o.push(`§7${P.hint}§r`); else if (!(id in (s.shown ??= {}))) s.shown[id] = now(); }
  for (const f of extra) { const l = attempt(() => f(p)); if (l) o.push(l); }
  if (o.length) p.onScreenDisplay.setActionBar(o.join("\n")); else if (s.drew) p.onScreenDisplay.setActionBar(" "); s.drew = o.length > 0;
}

export function initPowers() {
  world.afterEvents.itemStartUse.subscribe(({ source, itemStack }) => press(source, powerOf(itemStack.typeId)));
  world.afterEvents.itemStopUse.subscribe(({ source }) => release(source));
  world.afterEvents.itemReleaseUse.subscribe(({ source }) => release(source));
  // Striking with Piledriver in hand counts as a tap, which suits touch players who hit by tapping the target.
  world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p }) => { if (p.typeId === "minecraft:player" && holding(p) === "hh:piledriver") { piledriver.tap(p, st(p)); tell(p, "piledriver", "tap"); } });
  world.beforeEvents.entityHurt.subscribe((ev) => {
    const e = ev.hurtEntity;
    if (e.typeId === "minecraft:player" && ev.damageSource.cause === EntityDamageCause.fall) { const s = state.get(e.id); if (s && (s.air || s.soft > now())) ev.cancel = true; }
    if (e.typeId === "hh:dummy") { ev.cancel = true; }
  });
  onHit((target, amount) => { if (target.typeId !== "hh:dummy") return; dummyHit(target, amount); return false; });
  system.runInterval(() => { const all = world.getAllPlayers(); for (const p of all) attempt(() => frame(p)); if (now() % 4 === 0) for (const p of all) attempt(() => hud(p)); if (now() % 5 === 0) coolSlag(); }, 1);
}
const totals = new Map();
function dummyHit(e, n) {
  pose(e, "dummy.hit"); sound(e.dimension, "city.dummy", e.location, 0.9 + Math.random() * 0.2); const t = totals.get(e.id) ?? { sum: 0, at: 0, hits: 0 }; if (now() - t.at > 60) { t.sum = 0; t.hits = 0; } t.sum += n; t.hits++; t.at = now(); totals.set(e.id, t);
  e.nameTag = `§6${Math.round(n)}§r  §7${Math.round(t.sum)} in ${t.hits}`; later(70, () => { if (alive(e) && now() - t.at >= 60) e.nameTag = ""; });
}

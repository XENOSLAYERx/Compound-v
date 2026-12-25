// A player's file: what the street thinks of them, how badly the police want them, their standing at Halcyon, money, and mastery of each power.
import { system, world } from "@minecraft/server";
import { alive, attempt, clamp, ding, fx, later, mid, now, onHit, pose, sound, title } from "./lib.js";
import { MOVES, POWERS, glyph, hudPart, onPay, onPower, powerOf, st } from "./powers/index.js";
import { holding } from "./lib.js";

const BASE = { fame: 0, heat: 0, stand: 10, money: 2, saves: 0, jobs: 0, harm: 0, xp: {} }, open = new Map();
/** @returns {any} */
export function file(p) { let f = open.get(p.id); if (!f) { f = { ...BASE, xp: {}, ...(attempt(() => JSON.parse(String(p.getDynamicProperty("hh:file") ?? "{}")), {}) ?? {}) }; open.set(p.id, f); } return f; }
const dirty = new Set(); const mark = (p) => dirty.add(p.id);
/** @type {[number, string, string][]} */
export const FAME = [[-50, "Public menace", "§4"], [-25, "Feared", "§c"], [-8, "Bad news", "§6"], [8, "Nobody in particular", "§7"], [25, "Known on the block", "§a"], [50, "Local favourite", "§a"], [80, "City favourite", "§b"], [101, "Household name", "§6"]];
export const fameName = (n) => { const q = FAME.find(([k]) => n < k) ?? FAME[7]; return `${q[2]}${q[1]}`; };
/** @type {[number, string][]} */
export const RANK = [[15, "No contract"], [35, "Casual contractor"], [60, "Licensed contractor"], [85, "Adjuster"], [101, "Senior adjuster"]];
export const rankName = (n) => (RANK.find(([k]) => n < k) ?? RANK[4])[1];
const note = (p, t) => p.sendMessage(t);
export function fame(p, d, why) { const f = file(p), was = fameName(f.fame); f.fame = clamp(f.fame + d, -100, 100); mark(p); if (why) note(p, `${d > 0 ? "§a+" : "§c"}${d} reputation§r §7${why}`); const is = fameName(f.fame); if (is !== was) note(p, `§7The street now calls you: ${is}`); }
export function stand(p, d, why) { const f = file(p), was = rankName(f.stand); f.stand = clamp(f.stand + d, 0, 100); mark(p); if (why) note(p, `${d > 0 ? "§3+" : "§c"}${d} with Halcyon§r §7${why}`); if (rankName(f.stand) !== was) { note(p, `§3Halcyon Mutual: ${rankName(f.stand)}`); if (d > 0) ding(p, "ui.ready"); } }
export function money(p, d) { const f = file(p); if (f.money + d < 0) return false; f.money += d; mark(p); return true; }
/** Wanted level, 0 to 5. It fades while nobody official can see the player. */
export function heat(p, d, why) { const f = file(p), was = Math.floor(f.heat); f.heat = clamp(f.heat + d, 0, 5); f.heatAt = now(); mark(p); const is = Math.floor(f.heat); if (is > was) { ding(p, "city.siren", 1, 0.5); p.onScreenDisplay.setActionBar(`§cWanted: ${is} of 5${why ? `  §7${why}` : ""}`); } }
export const seen = (p) => { file(p).heatAt = now(); };
export const bump = (p, k, n = 1) => { const f = file(p); f[k] = (f[k] ?? 0) + n; mark(p); };

// ---- mastery: using a power teaches it -----------------------------------------------------------------------------------
export const STEPS = [0, 40, 120, 260, 480];
export const level = (p, id) => { const x = file(p).xp[id] ?? 0; let n = 1; while (n < 5 && x >= STEPS[n]) n++; return n; };
function learn(p, id, n) {
  if (!POWERS[id]) return; const f = file(p), was = level(p, id); f.xp[id] = (f.xp[id] ?? 0) + n; mark(p); const is = level(p, id); if (is === was) return;
  title(p, `${glyph(POWERS[id].icon)} §6Level ${is}`, `${POWERS[id].name}: cheaper and ready sooner`, 40); fx(p.dimension, "mastery", mid(p, 1.1)); fx(p.dimension, "reveal_ring", p.location, { r: 1, g: 0.8, b: 0.35 }); sound(p.dimension, "reveal.common", p.location, 1.1);
}
export function initFame() {
  onPower((p, id) => learn(p, id, 1)); onHit((e, n, by) => { if (by?.typeId === "minecraft:player" && alive(by)) learn(by, powerOf(holding(by)), 2); });
  onPay((p, id) => { const l = id ? level(p, id) - 1 : 0; return { cost: 1 - 0.07 * l, cool: 1 - 0.07 * l }; });
  system.runInterval(() => { for (const p of world.getAllPlayers()) { const f = file(p); if (f.heat > 0 && now() - (f.heatAt ?? 0) > 500) { f.heat = Math.max(0, f.heat - 0.25); mark(p); if (!f.heat) p.sendMessage("§7The police have lost interest in you."); } if (dirty.delete(p.id)) { const { heatAt, ...keep } = f; attempt(() => p.setDynamicProperty("hh:file", JSON.stringify(keep))); } } }, 100);
  world.afterEvents.playerLeave.subscribe(({ playerId }) => open.delete(playerId));
  hudPart((p) => { const h = Math.ceil(file(p).heat); return h > 0 ? glyph("star").repeat(h) + glyph("off").repeat(5 - h) : ""; });
}
export const setFile = (p, o) => { Object.assign(file(p), o); mark(p); };

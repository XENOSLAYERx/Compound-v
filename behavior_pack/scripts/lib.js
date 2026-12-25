// Shared helpers: vectors, effects with a per-player quality budget, targeting and damage.
import { system, world, MolangVariableMap, EntityDamageCause, CameraShakeType, BlockVolume, ItemStack } from "@minecraft/server";

export const NS = "hh";
export const v3 = (x, y, z) => ({ x, y, z });
export const add = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const mul = (a, k) => ({ x: a.x * k, y: a.y * k, z: a.z * k });
export const len = (a) => Math.hypot(a.x, a.y, a.z);
export const norm = (a) => { const l = len(a) || 1; return { x: a.x / l, y: a.y / l, z: a.z / l }; };
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
export const mid = (e, h = 1) => add(e.location, v3(0, h, 0));
export const yawTo = (a, b) => (Math.atan2(-(b.x - a.x), b.z - a.z) * 180) / Math.PI;
export const pick = (a) => a[Math.floor(Math.random() * a.length)];
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const chest = (p) => add(p.location, v3(0, 1.35, 0));
/** A point near the hand, so beams and ropes leave the body and not the eyes. */
export function hand(p, side = 1, forward = 0.7) {
  const d = p.getViewDirection(), r = norm(v3(-d.z, 0, d.x));
  return add(add(add(p.getHeadLocation(), v3(0, -0.35, 0)), r, 0.32 * side), d, forward);
}
export const alive = (e) => { try { return !!e && e.isValid; } catch { return false; } };
/** Runs something that may fail because the world moved on (somebody left, a chunk unloaded). A mistake in the code is still written to the log, once. */
export const attempt = (fn, fallback) => { try { return fn(); } catch (e) { fault(e); return fallback; } };
const faults = new Set();
export function fault(e) { if (!(e instanceof TypeError || e instanceof ReferenceError)) return; const t = `${e} ${String(e.stack ?? "").split("\n").slice(0, 3).join(" < ").trim()}`; if (faults.size < 40 && !faults.has(t)) { faults.add(t); console.warn("HH FAULT " + t); } }

// ---- settings ----------------------------------------------------------------------------------------------------
/** q scales particle counts inside each effect; budget caps emitters per tick; far is the draw distance in blocks. */
export const QUALITY = {
  low: { name: "Low", q: 0.5, budget: 18, far: 24, slag: 6, ghosts: 0, people: 8 },
  medium: { name: "Medium", q: 0.8, budget: 36, far: 40, slag: 14, ghosts: 2, people: 10 },
  high: { name: "High", q: 1.15, budget: 80, far: 64, slag: 28, ghosts: 5, people: 12 },
};
const settings = new Map();
export function prefs(p) {
  let s = settings.get(p.id);
  if (!s) {
    const saved = attempt(() => JSON.parse(String(p.getDynamicProperty("hh:prefs") ?? "null")));
    s = { quality: "medium", shake: true, flash: true, hud: true, ...(saved ?? {}) };
    if (!saved) {
      // Suggest a preset from the device; the player can change it in the Casebook.
      const tier = attempt(() => p.clientSystemInfo.memoryTier, 2);
      s.quality = tier <= 1 ? "low" : tier >= 4 ? "high" : "medium";
    }
    settings.set(p.id, s);
  }
  return s;
}
export function savePrefs(p, s) { settings.set(p.id, s); p.setDynamicProperty("hh:prefs", JSON.stringify(s)); }
export const forget = (id) => { settings.delete(id); spent.delete(id); };
export const quality = (p) => QUALITY[prefs(p).quality] ?? QUALITY.medium;
/** The most generous preset among nearby players decides shared, world-side detail such as slag and afterimages. */
export function worldQuality(dim, at) {
  let best = QUALITY.low;
  for (const p of near(dim, at, 48)) if (quality(p).q > best.q) best = quality(p);
  return best;
}
const near = (dim, at, r) => dim.getPlayers({ location: at, maxDistance: r });

// ---- effects -----------------------------------------------------------------------------------------------------
const spent = new Map();
export const stats = { emitters: 0, dropped: 0, last: 0, lastDropped: 0, total: 0, peak: 0 };
system.runInterval(() => { stats.last = stats.emitters; stats.total += stats.emitters; stats.peak = Math.max(stats.peak, stats.emitters); stats.lastDropped = stats.dropped; stats.emitters = stats.dropped = 0; spent.clear(); }, 1);
/** Spawns an effect for each nearby player at that player's own quality. `extra` effects are the first to be dropped. */
export function fx(dim, id, at, vars = {}, extra = false) {
  for (const p of near(dim, at, 64)) {
    const Q = quality(p), used = spent.get(p.id) ?? 0;
    if (dist(p.location, at) > Q.far || used >= Q.budget || (extra && used > Q.budget * (Q.q < 0.6 ? 0.35 : 0.65))) { stats.dropped++; continue; }
    if (!prefs(p).flash && FLASHES.has(id)) continue;
    const m = new MolangVariableMap();
    m.setFloat("variable.q", Q.q);
    for (const k in vars) m.setFloat("variable." + k, vars[k]);
    try { p.spawnParticle("hh:" + id, at, m); } catch (e) { fault(e); continue; }
    spent.set(p.id, used + 1); stats.emitters++;
  }
}
const FLASHES = new Set(["volt_flash", "volt_pillar", "nova_white", "tele_flash", "might_flash", "flame_flash", "rift_flash", "veil_flash", "shutter", "wildtype_shock"]);
export const dir = (d) => ({ dx: d.x, dy: d.y, dz: d.z });
/** A single stretched quad from a to b. */
export function line(dim, id, a, b, vars = {}, extra = false) { const d = sub(b, a), l = len(d); if (l > 0.2) fx(dim, id, a, { ...dir(norm(d)), len: l, ...vars }, extra); }
export const sound = (dim, id, at, pitch = 1, volume = 1) => attempt(() => dim.playSound("hh." + id, at, { pitch, volume }));
export const ding = (p, id, pitch = 1, volume = 1) => attempt(() => p.playSound("hh." + id, { pitch, volume }));
export function shake(dim, at, power, secs = 0.25, r = 14) {
  for (const p of near(dim, at, r)) if (prefs(p).shake) attempt(() => p.camera.addShake({ intensity: power * (1 - dist(p.location, at) / (r * 1.3)), duration: secs, type: CameraShakeType.Positional }));
}
/** One named slot per layer, so a new pose replaces the last one. */
export const pose = (e, anim, opts = {}) => attempt(() => e.playAnimation("animation.hh." + anim, { controller: "hh.pose", blendOutTime: 0.15, ...opts }));
export const holdPose = (e, anim) => pose(e, anim, { stopExpression: "!query.is_using_item", blendOutTime: 0.12 });

// ---- targeting and damage ----------------------------------------------------------------------------------------
const NOT = ["hh_fx", "ignore"];
const isTarget = (e) => alive(e) && e.typeId !== "minecraft:item" && e.typeId !== "minecraft:xp_orb" && !e.typeId.includes("arrow");
export function around(dim, at, r, self) { return dim.getEntities({ location: at, maxDistance: r, excludeFamilies: NOT }).filter((e) => e !== self && e.id !== self?.id && e.typeId !== "minecraft:player" && isTarget(e)); }
/** Generous aim for touch screens: a direct ray first, then the closest target inside a narrow cone. */
export function aim(p, range = 16, cone = 0.93) {
  const o = p.getHeadLocation(), d = p.getViewDirection();
  for (const h of p.getEntitiesFromViewDirection({ maxDistance: range, excludeFamilies: NOT })) if (h.entity.typeId !== "minecraft:player" && isTarget(h.entity)) return h.entity;
  let best, score = cone;
  for (const e of around(p.dimension, add(o, d, range / 2), range / 2 + 1, p)) {
    const to = sub(mid(e, 0.9), o), s = dot(norm(to), d) - len(to) * 0.002;
    if (s > score && clear(p.dimension, o, mid(e, 0.9))) { best = e; score = s; }
  }
  return best;
}
export function clear(dim, a, b) { const d = sub(b, a), l = len(d); return l < 0.5 || !attempt(() => dim.getBlockFromRay(a, norm(d), { maxDistance: l, includePassableBlocks: false })); }
/** Where the player is looking: the hit block face, or the end of the ray. */
export function look(p, range = 16) {
  const o = p.getHeadLocation(), d = p.getViewDirection(), h = attempt(() => p.dimension.getBlockFromRay(o, d, { maxDistance: range, includePassableBlocks: false }));
  return h ? { at: add(h.block.location, h.faceLocation), block: h.block, face: h.face, hit: true } : { at: add(o, d, range), hit: false };
}
const watchers = [];
/** Systems register here to react when a power lands on somebody (citizens fall, the runner gives up, heroes object). */
export const onHit = (fn) => watchers.push(fn);
export function hurt(target, amount, by, how) {
  if (!alive(target)) return false;
  for (const w of watchers) { const r = attempt(() => w(target, amount, by, how)); if (r === false) return true; }
  return attempt(() => target.applyDamage(amount, { cause: EntityDamageCause.entityAttack, damagingEntity: by }), false);
}
export function push(e, d, power, up = 0.2) {
  if (!alive(e) || e.typeId === "hh:dummy") return;
  const l = Math.hypot(d.x, d.z) || 1;
  attempt(() => (e.typeId === "minecraft:player" ? e.applyKnockback({ x: (d.x / l) * power, z: (d.z / l) * power }, up) : (e.clearVelocity(), e.applyImpulse(v3((d.x / l) * power * 0.55, up, (d.z / l) * power * 0.55)))));
}
export const ground = (dim, at, depth = 6) => { const h = attempt(() => dim.getBlockBelow(add(at, v3(0, 0.3, 0)), { maxDistance: depth, includePassableBlocks: false })); return h ? h.location.y + 1 : at.y; };
export const isAir = (dim, at) => attempt(() => dim.getBlock(at)?.isAir ?? false, false);

export function give(p, id, opts = {}) {
  const s = new ItemStack("hh:" + id, opts.amount ?? 1);
  if (opts.keep) s.keepOnDeath = true;
  if (opts.lore) s.setLore(opts.lore);
  const inv = p.getComponent("minecraft:inventory")?.container;
  const left = inv?.addItem(s);
  if (left) p.dimension.spawnItem(left, p.location);
}
export const holding = (p) => attempt(() => p.getComponent("minecraft:equippable")?.getEquipment("Mainhand")?.typeId);
export function take(p, id, n = 1) {
  const inv = p.getComponent("minecraft:inventory")?.container;
  if (!inv) return 0;
  let done = 0;
  for (let i = 0; i < inv.size && done < n; i++) {
    const it = inv.getItem(i);
    if (it?.typeId !== "hh:" + id) continue;
    const k = Math.min(n - done, it.amount); done += k;
    if (it.amount > k) { it.amount -= k; inv.setItem(i, it); } else inv.setItem(i, undefined);
  }
  return done;
}
export const has = (p, id) => { const inv = p.getComponent("minecraft:inventory")?.container; if (!inv) return false; for (let i = 0; i < inv.size; i++) if (inv.getItem(i)?.typeId === "hh:" + id) return true; return false; };
export const title = (p, a, b, stay = 40) => attempt(() => p.onScreenDisplay.setTitle(a, { subtitle: b, fadeInDuration: 6, stayDuration: stay, fadeOutDuration: 12 }));
export const later = (t, fn) => system.runTimeout(() => attempt(fn), t);
export const now = () => system.currentTick;
export const overworld = () => world.getDimension("overworld");
export const volume = (a, b) => new BlockVolume(a, b);

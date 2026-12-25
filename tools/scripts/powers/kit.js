// Building blocks shared by the powers. Nothing here has a look of its own: each power brings its own effects, motion and sound.
import { alive, add, around, attempt, chest, clear, dir, dist, dot, fx, ground, hurt, later, len, look, mid, mul, norm, now, push, shake, sound, sub, v3 } from "../lib.js";
export const right = (d) => norm(v3(-d.z, 0, d.x));
export const level = (d) => norm(v3(d.x, 0, d.z));
export const FLOOR = v3(0, 0.05, 0);
export const feet = (p, h = 0.05) => add(p.location, v3(0, h, 0));
export const floorAt = (dim, at, h = 0.05) => v3(at.x, ground(dim, add(at, v3(0, 0.4, 0)), 6) + h, at.z);
/** Between the eyes, pushed out far enough not to cover a first-person view. */
export function eye(p, side = 0, forward = 0.55) { const d = p.getViewDirection(); return add(add(add(p.getHeadLocation(), v3(0, -0.07, 0)), right(d), 0.14 * side), d, forward); }
export const mouth = (p, forward = 0.6) => add(add(p.getHeadLocation(), v3(0, -0.22, 0)), p.getViewDirection(), forward);
export const front = (p, f = 1.1, h = 1.25) => add(add(p.location, v3(0, h, 0)), p.getViewDirection(), f);
/** A shot that travels: `step` draws it each tick, `hit` runs once on a body, a wall or the end of its range. */
export function shot(p, { from, d, speed = 1.4, range = 22, r = 1.1, drop = 0, pierce = false, step, hit }) {
  const dim = p.dimension, seen = new Set(); let at = from, gone = 0, done = false, v = mul(d, speed);
  const tick = (i) => {
    if (done || !alive(p)) return; v = add(v, v3(0, -drop, 0)); const next = add(at, v), wall = !clear(dim, at, next), l = len(v);
    for (const e of around(dim, mul(add(at, next), 0.5), r + l / 2, p)) {
      if (seen.has(e.id)) continue; const c = mid(e, 0.9), t = Math.max(0, Math.min(1, dot(sub(c, at), v) / (l * l))); if (dist(add(at, v, t), c) > r + 0.45) continue;
      seen.add(e.id); hit(add(at, v, t), e, norm(v)); if (!pierce) { done = true; return; }
    }
    if (wall) { done = true; const h = attempt(() => dim.getBlockFromRay(at, norm(v), { maxDistance: l + 0.5, includePassableBlocks: false })); hit(h ? add(add(h.block.location, h.faceLocation), v, -0.05 / l) : at, null, norm(v), h); return; }
    at = next; gone += l; step?.(at, i, norm(v)); if (gone >= range) { done = true; hit(at, null, norm(v)); return; } later(1, () => tick(i + 1));
  };
  step?.(at, 0, d); tick(0);
}
/** Everyone in a sphere, nearest first: fn(entity, closeness 0..1, outward direction). */
export function blast(p, at, r, fn) { for (const e of around(p.dimension, at, r, p).sort((a, b) => dist(a.location, at) - dist(b.location, at))) { const o = sub(mid(e, 0.8), at); fn(e, 1 - Math.min(1, len(o) / (r * 1.4)), norm(v3(o.x, 0, o.z))); } }
/** Everyone in front of the player inside a cone. */
export function inFront(p, range, cone = 0.5, from = p.getHeadLocation()) { const d = p.getViewDirection(); return around(p.dimension, add(from, d, range / 2), range / 2 + 1.5, p).filter((e) => { const o = sub(mid(e, 1), from), l = len(o); return l < range + 0.8 && (l < 1.8 || dot(norm(o), d) > cone); }); }
/** Runs fn(i) for i = 0..n-1, one every `every` ticks. */
export function beats(n, every, fn) { for (let i = 0; i < n; i++) i ? later(i * every, () => fn(i)) : fn(0); }
/** Damage with the short freeze on the body that makes a blow read. */
export function strike(p, e, n, how, d, power = 0.6, up = 0.15) { hurt(e, n, p, how); if (power) push(e, d ?? sub(e.location, p.location), power, up); }
export const go = (p, d, f, up = 0) => { const h = level(d); attempt(() => p.applyKnockback({ x: h.x * f, z: h.z * f }, up)); };
/** Solid ground two blocks high somewhere along a line, for dashes and teleports. */
export const stand = (dim, at) => { for (const y of [0, 1, -1, 2, -2, 3]) { const b = v3(Math.floor(at.x), Math.floor(at.y) + y, Math.floor(at.z)), get = (k) => attempt(() => dim.getBlock(v3(b.x, b.y + k, b.z))); const u = get(-1), a = get(0), c = get(1); if (u && a && c && !u.isAir && !u.isLiquid && !passable(u) && passable(a) && passable(c)) return v3(b.x + 0.5, b.y, b.z + 0.5); } };
const passable = (b) => b.isAir || !(attempt(() => b.isSolid, true) ?? true);
export const slowmo = (e, t, a = 2) => attempt(() => e.addEffect("slowness", t, { amplifier: a, showParticles: false }));
export { alive, add, around, attempt, chest, clear, dir, dist, dot, fx, ground, hurt, later, len, look, mid, mul, norm, now, push, shake, sound, sub, v3 };

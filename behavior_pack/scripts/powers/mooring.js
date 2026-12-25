// MOORING. Pull on things as if roped to them: catch, hold, throw one problem into another.
import { add, aim, around, attempt, clear, dir, dist, flat, fx, ground, hand, holdPose, hurt, len, line, look, mid, mul, norm, now, pose, push, shake, sound, sub, v3, alive } from "../lib.js";

const RANGE = 18, heavy = (e) => ["hh:subject_zombie_perennial", "hh:dummy", "hh:halyard", "hh:tungsten", "minecraft:iron_golem", "minecraft:warden", "minecraft:ender_dragon", "minecraft:wither"].includes(e.typeId);
function rope(p, at) { const a = hand(p), m = add(mul(add(a, at), 0.5), v3(0, -0.12 * Math.min(4, dist(a, at) / 4), 0)); line(p.dimension, "mooring_rope", a, m); line(p.dimension, "mooring_rope", m, at); }
export function thrown(e, d, power, by) {
  const dim = e.dimension; attempt(() => { e.clearVelocity(); e.applyImpulse(add(mul(d, power), v3(0, 0.18, 0))); }); let done = false;
  for (let i = 2; i < 22; i += 2) later2(i, () => {
    if (done || !alive(e)) return; const at = mid(e, 0.8); fx(dim, "mooring_spray", at, {}, true);
    const o = around(dim, at, 1.9, e).find((x) => x.id !== by.id), wall = !clear(dim, at, add(at, d, 1.3)), v = attempt(() => len(e.getVelocity()), 1);
    if (o || wall || (i > 4 && v < 0.1)) { done = true; fx(dim, "mooring_splash", at); sound(dim, "mooring.slam", at); shake(dim, at, 0.3, 0.25); hurt(e, 9, by, "mooring"); if (o) { hurt(o, 9, by, "mooring"); push(o, d, 1.6, 0.3); } }
  });
}
import { later as later2 } from "../lib.js";
export const mooring = {
  icon: 2, name: "Mooring", hint: "Hold: catch, release to throw  Tap: yank  Sneak: slam or haul up",
  bar: (s) => (s.line && alive(s.line) ? 1 - Math.min(1, (now() - s.since) / 120) : Math.min(1, (now() - (s.free ?? -99)) / 24)),
  note: (s) => (s.line && alive(s.line) ? "§6HELD" : ""),
  tap(p, s) {
    if (now() - (s.free ?? -99) < 12) return; s.free = now(); const e = aim(p, RANGE); pose(p, "player.mooring_catch"); sound(p.dimension, "mooring.catch", p.location, 1.2);
    if (!e) return rope(p, look(p, 10).at);
    rope(p, mid(e, 1)); fx(p.dimension, "mooring_catch", mid(e, 1)); hurt(e, 2, p, "mooring"); if (!heavy(e)) { const d = sub(p.location, e.location); push(e, d, 0.6 + dist(p.location, e.location) * 0.17, 0.32); }
  },
  start(p, s) {
    const e = aim(p, RANGE); holdPose(p, "player.mooring_catch"); sound(p.dimension, "mooring.catch", p.location);
    if (!e || heavy(e)) { if (e) { rope(p, mid(e, 1)); sound(p.dimension, "ui.deny", p.location); } s.line = null; return; }
    s.line = e; s.since = now(); s.reach = Math.max(3.5, Math.min(7, dist(p.location, e.location))); fx(p.dimension, "mooring_catch", mid(e, 1)); s.cage = attempt(() => p.dimension.spawnEntity("hh:cage", e.location));
    hurt(e, 1, p, "mooring");
  },
  hold(p, s, t) {
    const e = s.line; if (t === 8) holdPose(p, "player.mooring_hold");
    if (!e || !alive(e)) { if (e) this.free(s); if (t % 6 === 0 && !e) { const n = aim(p, RANGE); if (n && !heavy(n)) this.start(p, s); } return; }
    const want = add(p.getHeadLocation(), p.getViewDirection(), s.reach); want.y = Math.max(want.y - 1, ground(p.dimension, want, 4) + 0.3); const d = sub(want, e.location), l = len(d);
    attempt(() => { e.clearVelocity(); e.applyImpulse(mul(d, Math.min(0.32, 0.9 / Math.max(l, 0.5)))); }); if (alive(s.cage)) attempt(() => s.cage.teleport(add(e.location, v3(0, -0.1, 0))));
    if (t % 2 === 0) rope(p, mid(e, 1)); if (t % 12 === 0) { fx(p.dimension, "mooring_hold", mid(e, 0.9), { rad: 1 }); fx(p.dimension, "mooring_knot", hand(p), { spin: 180 }, true); } if (t % 20 === 0) sound(p.dimension, "mooring.hold", e.location, 1, 0.7);
    for (const o of around(p.dimension, mid(e, 0.8), 1.7, e)) if (o.id !== p.id && l > 1.2 && now() - (s.bump ?? 0) > 8) { s.bump = now(); hurt(o, 5, p, "mooring"); push(o, d, 1.2); fx(p.dimension, "mooring_splash", mid(o, 1), {}, true); }
    if (now() - s.since > 120) { this.end(p, s, t); return false; }
  },
  end(p, s) {
    const e = s.line; this.free(s); if (!e || !alive(e)) return; const d = p.getViewDirection(); pose(p, "player.mooring_throw"); sound(p.dimension, "mooring.throw", p.location); fx(p.dimension, "mooring_release", mid(e, 1), dir(d)); thrown(e, d, 1.9, p);
  },
  free(s) { if (alive(s.cage)) attempt(() => s.cage.triggerEvent("hh:leave")); s.line = s.cage = null; s.free = now(); },
  sneak(p, s) {
    const dim = p.dimension; if (now() - (s.free ?? -99) < 20) return; s.free = now(); const e = aim(p, 12, 0.95);
    if (e && !heavy(e)) {
      pose(p, "player.mooring_slam"); rope(p, mid(e, 1)); fx(dim, "mooring_catch", mid(e, 1)); attempt(() => { e.clearVelocity(); e.applyImpulse(v3(0, 0.85, 0)); });
      later2(8, () => { if (!alive(e)) return; attempt(() => { e.clearVelocity(); e.applyImpulse(v3(0, -1.8, 0)); }); rope(p, mid(e, 1)); });
      later2(13, () => { if (!alive(e)) return; const at = v3(e.location.x, ground(dim, e.location, 8), e.location.z); fx(dim, "mooring_splash", at); fx(dim, "pile_crack", add(at, v3(0, 0.03, 0)), { rad: 2 }, true); sound(dim, "mooring.slam", at); shake(dim, at, 0.4, 0.3); hurt(e, 10, p, "mooring"); for (const o of around(dim, at, 3, e)) { hurt(o, 5, p, "mooring"); push(o, sub(o.location, at), 1, 0.35); } });
      return;
    }
    const L = look(p, 26); if (!L.hit) return sound(dim, "ui.deny", p.location);
    pose(p, "player.mooring_throw"); sound(dim, "mooring.catch", p.location, 0.8); fx(dim, "mooring_catch", L.at); const d = sub(L.at, p.location), up = Math.max(0.25, Math.min(1.35, 0.42 + d.y * 0.075)), f = Math.min(3.4, flat(L.at, p.location) * 0.22);
    for (let i = 0; i < 9; i += 2) later2(i, () => { rope(p, L.at); fx(dim, "mooring_tow", mid(p, 0.6), {}, true); }); const h = norm(v3(d.x, 0, d.z)); attempt(() => p.applyKnockback({ x: h.x * f, z: h.z * f }, up)); s.soft = now() + 60;
  },
  tick() {},
};

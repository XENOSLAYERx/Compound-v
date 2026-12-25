// PILEDRIVER. Weight on demand: light, light, heavy; or go up and come down.
import { add, aim, around, attempt, dir, dist, dot, fx, ground, hand, holdPose, hurt, mid, norm, now, pose, push, shake, sound, sub, v3 } from "../lib.js";

function slam(p, s) {
  const dim = p.dimension, y = ground(dim, p.location, 4), at = v3(p.location.x, y, p.location.z), k = Math.min(1, Math.max(0.25, (s.top - at.y) / 14)), r = 3.5 + 4.5 * k; s.air = null; pose(p, "player.pile_slam");
  sound(dim, "pile.slam", at, 1.15 - k * 0.35); shake(dim, at, 0.4 + k * 0.7, 0.45, 22); const f = add(at, v3(0, 0.04, 0)); fx(dim, "pile_ring", f, { rad: r }); fx(dim, "pile_crack", f, { rad: r * 0.6 }); fx(dim, "pile_column", f); fx(dim, "pile_dust", f, { rad: r }); fx(dim, "pile_chips", f, { rad: r * 0.7 }, true);
  if (k > 0.3) attempt(() => dim.spawnEntity("hh:rubble", at));
  for (const e of around(dim, at, r, p)) { const q = 1 - dist(e.location, at) / (r * 1.6); hurt(e, (6 + 14 * k) * q, p, "piledriver"); push(e, sub(e.location, at), 1 + k, 0.35 + 0.35 * k); }
}
export const piledriver = {
  icon: 4, name: "Piledriver", hint: "Tap: light, light, heavy  Hold: leap, then slam  Sneak: stomp",
  bar: (s) => (s.press ?? 0) / 24,
  pips: (s) => [now() - (s.last ?? -99) < 26 ? s.combo ?? 0 : 0, 3],
  note: (s) => (s.air ? "§6DROP" : ""),
  tap(p, s) {
    if (s.air) { attempt(() => p.applyKnockback({ x: 0, z: 0 }, -2.4)); return; }
    if (s.cool > now()) return; const dim = p.dimension; if (now() - (s.last ?? -99) > 26) s.combo = 0; s.combo = ((s.combo ?? 0) % 3) + 1; s.last = now(); const big = s.combo === 3; s.cool = now() + (big ? 13 : 6);
    pose(p, big ? "player.pile_hook" : s.combo === 1 ? "player.pile_jab_r" : "player.pile_jab_l"); const d = p.getViewDirection(), h = norm(v3(d.x, 0, d.z));
    s.later(big ? 5 : 2, () => {
      const at = add(mid(p, 1.15), d, big ? 1.9 : 1.6), hits = around(dim, at, big ? 2.6 : 1.9, p).filter((e) => dot(norm(sub(mid(e, 1), mid(p, 1))), d) > 0.2); attempt(() => p.applyKnockback({ x: h.x * (big ? 0.7 : 0.35), z: h.z * (big ? 0.7 : 0.35) }, 0));
      fx(dim, big ? "pile_hook" : "pile_jab", at); sound(dim, big ? "pile.hook" : "pile.jab", at, hits.length ? 1 : 1.3, hits.length ? 1 : 0.5); if (big && hits.length) shake(dim, at, 0.45, 0.25, 9);
      for (const e of hits) { hurt(e, big ? 11 : 5, p, "piledriver"); push(e, h, big ? 2.6 : 0.5, big ? 0.55 : 0.12); if (big) { fx(dim, "pile_chips", mid(e, 0.8), { rad: 1.2 }, true); s.later(9, () => { const w = add(mid(e, 0.8), h, 1.2); if (dist(e.location, p.location) > 2 && attempt(() => dim.getBlock(w)?.isSolid)) { hurt(e, 5, p, "piledriver"); fx(dim, "pile_dust", mid(e, 0.8), { rad: 1.5 }); sound(dim, "pile.jab", e.location, 0.7); } }); } }
    });
  },
  start(p, s) { if (s.air) { this.tap(p, s); return false; } holdPose(p, "player.pile_crouch"); sound(p.dimension, "pile.press", p.location); },
  hold(p, s, t) { s.press = Math.min(24, t); if (t % 5 === 0) fx(p.dimension, "pile_press", add(p.location, v3(0, 0.05, 0))); if (t === 24) sound(p.dimension, "ui.ready", p.location); },
  end(p, s, t) {
    const k = Math.min(1, t / 24), d = p.getViewDirection(), h = norm(v3(d.x, 0, d.z)); s.press = 0; pose(p, "player.pile_leap", { stopExpression: "query.is_on_ground && query.anim_time > 0.3" }); sound(p.dimension, "pile.leap", p.location, 1.2 - k * 0.3); fx(p.dimension, "pile_dust", add(p.location, v3(0, 0.05, 0)), { rad: 1.5 + k });
    const f = 0.6 + k * 1.5; attempt(() => p.applyKnockback({ x: h.x * f, z: h.z * f }, 0.75 + k * 0.75)); s.air = now(); s.top = p.location.y;
  },
  sneak(p, s) { if (s.cool > now() || s.air) return; s.cool = now() + 24; s.top = p.location.y + 4; slam(p, s); },
  tick(p, s) { if (!s.air) return; s.top = Math.max(s.top, p.location.y); if (now() - s.air > 6 && (p.isOnGround || p.isInWater)) { p.isInWater ? (s.air = null) : slam(p, s); s.soft = now() + 10; } else if (now() - s.air > 160) s.air = null; },
};

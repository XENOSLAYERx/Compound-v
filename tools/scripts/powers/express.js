// EXPRESS. The body keeps a timetable: dash again while the lamp is green and momentum carries over.
import { add, around, attempt, dir, dist, fx, holdPose, hurt, isAir, len, look, mid, mul, norm, now, pose, push, shake, sound, sub, v3, worldQuality, ground } from "../lib.js";

const MAX = 5;
function dash(p, s, power) {
  const dim = p.dimension, d = p.getViewDirection(), h = norm(v3(d.x, 0, d.z)), onTime = s.window && now() >= s.window[0] && now() <= s.window[1];
  s.mom = onTime ? Math.min(MAX, (s.mom ?? 0) + 1) : 1; const k = power + (s.mom - 1) * 0.35, from = p.location;
  pose(p, "player.express_dash"); sound(dim, "express.go", from, 0.9 + s.mom * 0.08); if (onTime) fx(dim, "express_lamp", mid(p, 2.3), { hot: s.mom / MAX });
  attempt(() => p.applyKnockback({ x: h.x * k * 1.7, z: h.z * k * 1.7 }, p.isOnGround ? 0.12 : 0.05 + Math.max(0, d.y) * 0.5));
  fx(dim, "express_rail", add(from, v3(0, 0.1, 0)), dir(h)); const seen = new Set(), ghosts = worldQuality(dim, from).ghosts;
  for (let i = 0; i < 9; i++) s.later(i, () => {
    if (i % 2 === 0) fx(dim, "express_wake", mid(p, 0.9), dir(h)); if (i % 3 === 0) fx(dim, "express_step", add(p.location, v3(0, 0.1, 0)), dir(h), true);
    if (i < ghosts * 2 && i % 2 === 0) attempt(() => { const g = dim.spawnEntity("hh:afterimage", p.location); g.setRotation({ x: 0, y: p.getRotation().y }); });
    for (const e of around(dim, mid(p, 1), 2, p)) { if (seen.has(e.id)) continue; seen.add(e.id); hurt(e, 3 + s.mom * 2.2, p, "express"); push(e, h, 0.9 + s.mom * 0.35, 0.28); fx(dim, "express_hit", mid(e, 1)); sound(dim, "express.hit", e.location, 0.9 + s.mom * 0.06); if (s.mom >= 3) shake(dim, e.location, 0.15 + s.mom * 0.05, 0.15, 8); }
  });
  s.window = [now() + 8, now() + 20]; s.ready = false;
}
export const express = {
  icon: 1, name: "Express", hint: "Tap in time: chain  Hold: launch  Sneak: brake",
  bar: (s) => (s.mom ?? 0) / MAX,
  note: (s) => { const w = s.window; return !w ? "" : now() < w[0] ? "§7..." : now() <= w[1] ? "§aNOW" : ""; },
  tap(p, s) { if (s.cool > now()) return; s.cool = now() + 5; dash(p, s, 1.15); },
  start(p) { holdPose(p, "player.express_set"); sound(p.dimension, "express.set", p.location); },
  hold(p, s, t) { if (t % 5 === 0) fx(p.dimension, "express_set", add(p.location, v3(0, 0.1, 0))); if (t === 20) sound(p.dimension, "ui.ready", p.location); if (s.mom > 1) s.window = [now(), now() + 12]; },
  end(p, s, t) { dash(p, s, 1.2 + Math.min(t, 20) * 0.075); shake(p.dimension, p.location, 0.12, 0.15, 5); },
  sneak(p, s) {
    const m = s.mom ?? 0, dim = p.dimension, d = p.getViewDirection(), h = norm(v3(d.x, 0, d.z)); pose(p, "player.express_brake"); sound(dim, "express.brake", p.location); fx(dim, "express_brake", add(p.location, v3(0, 0.1, 0)), dir(h));
    attempt(() => p.clearVelocity()); if (m < 1) return;
    for (const e of around(dim, add(mid(p, 1), h, 2.5), 3 + m * 0.5, p)) { hurt(e, 2 + m * 2, p, "express"); push(e, sub(e.location, p.location), 1 + m * 0.45, 0.3); fx(dim, "express_hit", mid(e, 1), {}, true); }
    s.mom = 0; s.window = null;
  },
  tick(p, s) { if (s.window && now() === s.window[0]) { fx(p.dimension, "express_lamp", mid(p, 2.3), { hot: (s.mom ?? 1) / MAX }); } if (s.window && now() > s.window[1] + 14) { s.mom = Math.max(0, (s.mom ?? 0) - 1); s.window = s.mom ? [now() - 40, now() - 1] : null; } },
};

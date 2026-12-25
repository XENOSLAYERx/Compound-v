// HEAT VISION and NOVA BLAST. Two kinds of light: a thin blade of heat from the eyes, and a small star between the hands.
import { aim, holdPose, line, pose, prefs, worldQuality } from "../lib.js";
import { FLOOR, add, alive, around, attempt, beats, blast, clear, dir, dist, dot, eye, feet, floorAt, front, fx, go, ground, hurt, later, len, level, look, mid, mul, norm, now, push, right, shake, shot, slowmo, sound, strike, sub, v3 } from "./kit.js";

const NORMAL = { Up: v3(0, 1, 0), Down: v3(0, -1, 0), North: v3(0, 0, -1), South: v3(0, 0, 1), East: v3(1, 0, 0), West: v3(-1, 0, 0) };
/** What a ray from the eyes meets first: a body or a face of a block. */
function ray(p, range, d = p.getViewDirection()) {
  const o = p.getHeadLocation(), h = attempt(() => p.dimension.getBlockFromRay(o, d, { maxDistance: range, includePassableBlocks: false })), wall = h ? add(h.block.location, h.faceLocation) : add(o, d, range), L = dist(o, wall); let best, bd = L;
  for (const e of around(p.dimension, add(o, d, L / 2), L / 2 + 1, p)) { const c = mid(e, 1), t = dot(sub(c, o), d); if (t < 0.6 || t > bd) continue; const q = add(o, d, t), off = Math.hypot(q.x - c.x, q.z - c.z); if (off < 0.75 && Math.abs(q.y - c.y) < 1.25) { best = e; bd = t; } }
  return best ? { e: best, at: add(o, d, bd - 0.35), n: mul(d, -1) } : { at: add(wall, d, -0.06), n: h ? NORMAL[h.face] ?? v3(0, 1, 0) : null };
}
function burnBeam(p, at, k = 1) {
  const dim = p.dimension;
  for (const s of [-1, 1]) { const a = eye(p, s); line(dim, "heat_core", a, at, { k }); line(dim, "heat_lick", a, at, {}, s > 0); }
  const a = eye(p, 0, 0.7); line(dim, "heat_haze", a, at, { k }); line(dim, "heat_spit", a, at, {}, true);
}
export const heat = {
  name: "Heat Vision", rarity: "epic", tip: ["Twin bolts", "Burning beam", "Sweep"], cost: { tap: 6, start: 6, hold: 0.55, sneak: 26 }, cd: { tap: 7, sneak: 60 },
  tap(p, s) {
    const dim = p.dimension; pose(p, "player.heat_snap"); beats(2, 3, (i) => {
      const side = i ? 1 : -1, d = p.getViewDirection(), a = eye(p, side); fx(dim, "heat_iris", a, { k: 0.5 }); fx(dim, "heat_muzzle", a); sound(dim, "heat.bolt", a, 1 + i * 0.12);
      shot(p, { from: a, d, speed: 2.2, range: 26, r: 0.7, step: (at, n, v) => { line(dim, "heat_core", add(at, v, -2.6), at); line(dim, "heat_lick", add(at, v, -2.2), at); fx(dim, "heat_ember", at, {}, true); }, hit: (at, e, v, h) => { const n = h ? NORMAL[h.face] : mul(v, -1); fx(dim, "heat_splash", at); fx(dim, "heat_bloom", at); fx(dim, "heat_sparks", at, dir(n)); if (h) { fx(dim, "heat_scar", add(at, n, 0.03), dir(n)); fx(dim, "heat_wisp", at, {}, true); } if (e) { strike(p, e, 4, "heat", v, 0.35); attempt(() => e.setOnFire(2, true)); fx(dim, "heat_smoke", at, {}, true); } } });
    });
  },
  start(p, s) { s.lit = 0; holdPose(p, "player.heat_hold"); sound(p.dimension, "heat.charge", p.location); },
  hold(p, s, t) {
    const dim = p.dimension, k = Math.min(1, t / 9);
    if (t < 9) { for (const i of [-1, 1]) { fx(dim, "heat_iris", eye(p, i, 0.5), { k }); } if (t % 3 === 0) { fx(dim, "heat_gather", eye(p, 0, 0.6)); fx(dim, "heat_rise", eye(p, 0, 0.4), {}, true); } return; }
    if (t === 9) { sound(dim, "heat.open", p.location); fx(dim, "heat_flare", eye(p, 0, 0.7), { k: 1 }); shake(dim, p.location, 0.15, 0.2, 6); }
    const r = ray(p, 26); burnBeam(p, r.at); if (t % 2 === 0) { fx(dim, "heat_flare", eye(p, 0, 0.6), { k: 0.6 }); for (const i of [-1, 1]) fx(dim, "heat_iris", eye(p, i, 0.5), { k: 0.8 }); } if ((t - 9) % 20 === 0) sound(dim, "heat.beam", p.location);
    const N = r.n ?? mul(p.getViewDirection(), -1); fx(dim, "heat_splash", r.at); fx(dim, "heat_bloom", r.at); if (t % 2 === 0) fx(dim, "heat_sparks", r.at, dir(N)); if (t % 4 === 0) fx(dim, "heat_smoke", add(r.at, N, 0.2)); if (t % 5 === 0) fx(dim, "heat_drip", r.at, dir(N), true);
    if (r.e) { if (t % 4 === 0) { hurt(r.e, 3, p, "heat"); attempt(() => r.e.setOnFire(4, true)); push(r.e, p.getViewDirection(), 0.18, 0.05); } }
    else if (r.n) { // the burn drags a molten line behind it
      const last = s.scar, gap = last ? dist(last, r.at) : 9; if (gap > 0.34) { const n = gap < 3 ? Math.min(4, Math.ceil(gap / 0.4)) : 1; for (let i = 1; i <= n; i++) fx(dim, "heat_scar", add(gap < 3 ? add(last, sub(r.at, last), i / n) : r.at, r.n, 0.03 + Math.random() * 0.01), dir(r.n)); s.scar = r.at; if (Math.random() < 0.5) fx(dim, "heat_wisp", r.at, {}, true); }
    }
  },
  end(p, s, t = 0) { const dim = p.dimension; s.scar = null; pose(p, "player.heat_off"); sound(dim, "heat.off", p.location); for (const i of [-1, 1]) { fx(dim, "heat_wisp", eye(p, i, 0.4)); fx(dim, "heat_ember", eye(p, i, 0.5)); } beats(3, 4, () => fx(dim, "heat_rise", eye(p, 0, 0.45), {}, true)); },
  sneak(p, s) { // one sweep left to right; the line it cut erupts a moment later
    const dim = p.dimension, d0 = level(p.getViewDirection()), R = right(d0), N = 13, marks = []; pose(p, "player.heat_sweep"); sound(dim, "heat.charge", p.location, 1.4); fx(dim, "heat_gather", eye(p));
    for (let i = 0; i < N; i++) later(5 + i, () => {
      if (!alive(p)) return; const u = (i / (N - 1)) * 2 - 1, far = add(add(p.location, d0, 7.5 - Math.abs(u) * 1.6), R, u * 6), at0 = v3(far.x, p.location.y + 0.1, far.z), o = p.getHeadLocation(), d = norm(sub(at0, o)), h = attempt(() => dim.getBlockFromRay(o, d, { maxDistance: 13, includePassableBlocks: false })), at = h ? add(add(h.block.location, h.faceLocation), d, -0.05) : floorAt(dim, far);
      if (i === 0) sound(dim, "heat.open", p.location, 1.2); burnBeam(p, at); fx(dim, "heat_splash", at); fx(dim, "heat_bloom", at); fx(dim, "heat_sparks", at, dir(h ? NORMAL[h.face] ?? FLOOR : v3(0, 1, 0)), i % 2 === 1); marks.push(at);
      if (!h || h.face === "Up") fx(dim, "heat_scar", add(at, v3(0, 0.04, 0)), { dx: 0, dy: 1, dz: 0 });
    });
    for (let i = 0; i < N; i++) later(20 + Math.floor(i * 0.8), () => { const at = marks[i]; if (!at) return; fx(dim, "heat_erupt", at); fx(dim, "heat_pool", add(at, v3(0, 0.06, 0)), {}, true); if (i % 2 === 0) { fx(dim, "heat_glob", at); fx(dim, "heat_smoke", add(at, v3(0, 0.7, 0)), {}, true); } if (i % 4 === 0) { sound(dim, "heat.erupt", at, 0.9 + i * 0.03); shake(dim, at, 0.3, 0.2, 12); } for (const e of around(dim, at, 1.7, p)) if (now() - (s.swept?.[e.id] ?? -99) > 10) { (s.swept ??= {})[e.id] = now(); strike(p, e, 8, "heat", sub(e.location, p.location), 0.9, 0.5); attempt(() => e.setOnFire(5, true)); } });
    later(34, () => { s.swept = null; if (alive(p)) this.end(p, s); });
  },
};

export const nova = {
  name: "Energy Blast", rarity: "legendary", tip: ["Palm bolt", "Charge and burst", "Dazzle"], cost: { tap: 9, start: 10, hold: 0.8, sneak: 22 }, cd: { tap: 9, sneak: 70 },
  tap(p, s) {
    const dim = p.dimension; s.arm = -(s.arm ?? 1); pose(p, s.arm > 0 ? "player.nova_palm_r" : "player.nova_palm_l"); const g = () => add(add(front(p, 0.75, 1.3), right(p.getViewDirection()), 0.3 * s.arm), v3(0, 0, 0)); fx(dim, "nova_draw", g(), { k: 0 }); sound(dim, "nova.palm", p.location, 1 + Math.random() * 0.1);
    later(3, () => { const a = g(), d = p.getViewDirection(); fx(dim, "nova_ray", a, { k: 0.25 }); go(p, mul(d, -1), 0.25);
      shot(p, { from: a, d, speed: 1.5, range: 26, r: 0.8, step: (at) => { fx(dim, "nova_bolt", at); fx(dim, "nova_tail", at); }, hit: (at, e, v) => { fx(dim, "nova_pop", at); fx(dim, "nova_shards", at); fx(dim, "nova_ray", at, { k: 0.5 }); fx(dim, "nova_smoke", at, {}, true); sound(dim, "nova.pop", at); shake(dim, at, 0.25, 0.18, 9); blast(p, at, 2.4, (o, q, w) => strike(p, o, o === e ? 7 : 4, "nova", w, 0.8, 0.25)); } }); });
  },
  start(p, s) { holdPose(p, "player.nova_charge"); sound(p.dimension, "nova.charge", p.location); s.sun = 0; },
  hold(p, s, t) {
    const dim = p.dimension, k = Math.min(1, t / 36); s.sun = k; const at = front(p, 1.0 + k * 0.35, 1.2); slowmo(p, 6, 1);
    fx(dim, "nova_sun", at, { k }); if (t % 2 === 0) fx(dim, "nova_ray", at, { k: k * 0.7 }); if (t % 3 === 0) fx(dim, "nova_draw", at, { k }); if (t % 8 === 0) fx(dim, "nova_lift", feet(p), {}, true); if (t % 20 === 19) { sound(dim, "nova.charge", p.location, 1 + k * 0.5); shake(dim, p.location, 0.08 + k * 0.12, 0.4, 7); }
    if (t === 36) { sound(dim, "ui.ready", p.location); fx(dim, "nova_pop", at, {}); } if (k > 0.4 && t % 5 === 0) blast(p, p.location, 5, (e, q, w) => push(e, mul(w, -1), 0.3 * k, 0.02)); if (t > 90) { this.end(p, s, t); return false; }
  },
  end(p, s, t = 0) {
    const dim = p.dimension, k = Math.max(0.15, s.sun ?? 0), r = 3 + 6 * k, c = add(p.location, v3(0, 1.1, 0)); s.sun = 0; pose(p, "player.nova_burst"); sound(dim, "nova.burst", p.location, 1.25 - k * 0.4); shake(dim, c, 0.4 + k * 0.8, 0.5, 24); fx(dim, "nova_white", c);
    fx(dim, "nova_front", c, { rad: r }); fx(dim, "nova_shards", c); fx(dim, "nova_ground", floorAt(dim, p.location), { rad: r }); fx(dim, "nova_scald", feet(p), { rad: r }); later(2, () => { fx(dim, "nova_front", c, { rad: r * 0.7 }, true); fx(dim, "nova_smoke", c); fx(dim, "nova_shards", c, {}, true); }); beats(6, 1, (i) => { const a = (i / 6) * 6.28, at = add(c, v3(Math.cos(a) * r * 0.55, 0, Math.sin(a) * r * 0.55)); fx(dim, "nova_pop", at, {}, true); });
    blast(p, c, r, (e, q, w) => { strike(p, e, (7 + 17 * k) * (0.5 + q / 2), "nova", w, 1.4 + 1.6 * k, 0.4 + 0.3 * k); later(1, () => fx(dim, "nova_tail", mid(e, 1), {}, true)); });
  },
  sneak(p, s) { // a flash that blinds without harming
    const dim = p.dimension, at = front(p, 0.8, 1.4); pose(p, "player.nova_dazzle"); sound(dim, "nova.dazzle", p.location); fx(dim, "nova_draw", at, { k: 0.6 });
    later(5, () => { fx(dim, "nova_white", at); fx(dim, "nova_ray", at, { k: 1.6 }); beats(5, 2, (i) => fx(dim, "nova_ray", at, { k: 1.4 - i * 0.25 })); fx(dim, "nova_front", at, { rad: 8 }); fx(dim, "nova_shards", at); fx(dim, "nova_lift", p.location); beats(6, 2, (i) => fx(dim, i % 2 ? "nova_shards" : "nova_lift", i % 2 ? at : p.location, {}, i > 2)); blast(p, p.location, 9, (e, q, w) => { slowmo(e, 80, 3); attempt(() => e.addEffect("weakness", 100, { amplifier: 1, showParticles: false })); hurt(e, 1, p, "nova"); beats(4, 14, () => alive(e) && fx(dim, "daze", add(e.location, v3(0, 2.2, 0)))); }); });
  },
  tick() {},
};

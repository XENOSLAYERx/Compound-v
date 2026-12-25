// LIGHTNING, ICE and FIRE. Lightning is instant and jagged; ice is slow, sharp and stays; fire rolls and spreads.
import { aim, holdPose, line, pose } from "../lib.js";
import { FLOOR, add, alive, around, attempt, beats, blast, clear, dir, dist, dot, feet, floorAt, front, fx, go, ground, hurt, inFront, later, len, level, look, mid, mul, norm, now, push, right, shake, shot, slowmo, sound, strike, sub, v3 } from "./kit.js";
const J = (r) => v3((Math.random() - 0.5) * r, (Math.random() - 0.5) * r, (Math.random() - 0.5) * r), hand = (p, s = 1, f = 0.7) => add(front(p, f, 1.25), right(p.getViewDirection()), 0.32 * s);

/** One jagged bolt made of straight pieces, with side forks and an afterglow. */
export function arc(dim, a, b, w = 0.5, forks = 2) {
  const L = dist(a, b), n = Math.max(2, Math.min(7, Math.round(L / 2.1))), pts = [a]; for (let i = 1; i < n; i++) pts.push(add(add(a, sub(b, a), i / n), J(0.5 + L * 0.055))); pts.push(b);
  for (let i = 0; i < n; i++) { line(dim, "volt_seg", pts[i], pts[i + 1], { w }); line(dim, "volt_after", pts[i], pts[i + 1], { w }, i % 2 === 1); }
  for (let f = 0; f < forks; f++) { const q = pts[1 + Math.floor(Math.random() * (n - 1))]; line(dim, "volt_seg", q, add(q, J(3)), { w: w * 0.55 }, true); }
}
function shockHit(p, e, n, d) { const dim = p.dimension, at = mid(e, 1); fx(dim, "volt_flash", at); fx(dim, "volt_star", at); fx(dim, "volt_sparks", at); strike(p, e, n, "volt", d, 0.25, 0.12); slowmo(e, 14, 3); beats(4, 4, () => alive(e) && fx(dim, "volt_wrap", add(e.location, v3(0, 1, 0)), {}, true)); }
export const volt = {
  name: "Lightning", rarity: "rare", tip: ["Chain bolt", "Storm strike", "Shock nova"], cost: { tap: 9, start: 8, hold: 0.7, sneak: 24 }, cd: { tap: 9, sneak: 50 },
  tap(p, s) {
    const dim = p.dimension, d = p.getViewDirection(); pose(p, "player.volt_tag"); const a = hand(p); fx(dim, "volt_ball", a, { k: 0.4 }); fx(dim, "volt_finger", a);
    later(2, () => {
      const from = hand(p), e = aim(p, 20, 0.92); sound(dim, "volt.bolt", p.location, 0.95 + Math.random() * 0.12); if (!e) { const L = look(p, 18); arc(dim, from, L.at, 0.5); fx(dim, "volt_star", L.at); fx(dim, "volt_sparks", L.at); if (L.hit && L.face === "Up") fx(dim, "volt_burn", add(L.at, v3(0, 0.04, 0))); return; }
      const hit = new Set([e.id]); let cur = e, src = from; arc(dim, src, mid(e, 1), 0.6, 3); later(2, () => alive(e) && arc(dim, hand(p), mid(e, 1), 0.4, 1)); shockHit(p, e, 6, d); shake(dim, e.location, 0.2, 0.15, 8);
      const jump = (n) => { if (n > 3 || !alive(cur)) return; const nx = around(dim, cur.location, 6.5, p).filter((o) => !hit.has(o.id)).sort((x, y) => dist(x.location, cur.location) - dist(y.location, cur.location))[0]; if (!nx) return; hit.add(nx.id); arc(dim, mid(cur, 1), mid(nx, 1), 0.5 - n * 0.07, 1); sound(dim, "volt.zap", nx.location, 1 + n * 0.15); shockHit(p, nx, 5 - n, sub(nx.location, cur.location)); cur = nx; later(3, () => jump(n + 1)); }; later(3, () => jump(1));
    });
  },
  start(p, s) { holdPose(p, "player.volt_charge"); sound(p.dimension, "volt.charge", p.location); },
  hold(p, s, t) {
    const dim = p.dimension, k = Math.min(1, t / 26), up = add(p.location, v3(0, 2.75 + Math.sin(t) * 0.05, 0)); s.volts = k; fx(dim, "volt_ball", up, { k }); fx(dim, "volt_halo", up, { k }); if (t % 2 === 0) line(dim, "volt_seg", up, add(p.location, v3((Math.random() - 0.5) * 0.9, 1.4 + Math.random() * 0.5, (Math.random() - 0.5) * 0.9)), { w: 0.18 }); if (t % 4 === 0) fx(dim, "volt_draw", up); if (t % 5 === 0) fx(dim, "volt_creep", feet(p, 0.02), { rad: 1 + k }, true); if (t % 6 === 0) fx(dim, "volt_wrap", add(p.location, v3(0, 1, 0)), {}, true); if (t % 20 === 19) sound(dim, "volt.charge", p.location, 1 + k * 0.4); if (t === 26) sound(dim, "ui.ready", p.location);
    const e = aim(p, 26, 0.9), L = e ? e.location : look(p, 26).at, g = floorAt(dim, L); s.mark = g; if (t % 4 === 0) fx(dim, "volt_creep", g, { rad: 1.2 }); if (t > 100) { this.end(p, s, t); return false; }
  },
  end(p, s, t = 0) {
    const dim = p.dimension, k = Math.max(0.25, s.volts ?? 0), g = s.mark ?? feet(p); pose(p, "player.volt_call"); sound(dim, "volt.release", p.location); arc(dim, add(p.location, v3(0, 2.8, 0)), add(p.location, v3(0, 9, 0)), 0.5, 1);
    later(5, () => { fx(dim, "volt_draw", add(g, v3(0, 3, 0))); fx(dim, "volt_ring", g, { rad: 1.2 }); });
    later(9, () => {
      const top = add(g, v3((Math.random() - 0.5) * 5, 17, (Math.random() - 0.5) * 5)); arc(dim, top, g, 1.1, 4); arc(dim, add(top, J(3)), g, 0.6, 2); for (let y = 0; y < 3; y++) fx(dim, "volt_pillar", add(g, v3(0, 1.8 + y * 3.8, 0))); sound(dim, "volt.thunder", g, 1.1 - k * 0.2); shake(dim, g, 0.5 + k * 0.6, 0.45, 26); fx(dim, "volt_flash", add(g, v3(0, 1, 0))); fx(dim, "volt_burn", add(g, v3(0, 0.02, 0))); fx(dim, "volt_ring", g, { rad: 3 + 3 * k }); fx(dim, "volt_creep", g, { rad: 3 + 2 * k }); fx(dim, "volt_sparks", add(g, v3(0, 0.4, 0))); fx(dim, "volt_star", add(g, v3(0, 0.6, 0)));
      later(2, () => { arc(dim, top, g, 0.8, 2); fx(dim, "volt_pillar", add(g, v3(0, 2, 0))); }); beats(4, 4, (i) => fx(dim, "volt_creep", g, { rad: 3 + 2 * k - i * 0.6 }, true)); blast(p, g, 3 + 2.5 * k, (e, q, w) => { shockHit(p, e, (8 + 14 * k) * (0.4 + q * 0.6), w); push(e, w, 1, 0.45); });
    }); s.volts = 0;
  },
  sneak(p, s) {
    const dim = p.dimension, g = floorAt(dim, p.location); pose(p, "player.volt_ground"); sound(dim, "volt.release", p.location, 0.85); fx(dim, "volt_draw", front(p, 0.2, 0.8)); fx(dim, "volt_ball", front(p, 0.4, 0.5), { k: 0.6 });
    later(5, () => { fx(dim, "volt_flash", add(g, v3(0, 0.3, 0))); fx(dim, "volt_burn", g); sound(dim, "volt.thunder", g, 1.5, 0.8); shake(dim, g, 0.45, 0.3, 16); for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.283 + Math.random() * 0.4; let q = g; for (let j = 1; j <= 3; j++) { const n = floorAt(dim, add(g, v3(Math.cos(a + (Math.random() - 0.5) * 0.5) * j * 2.1, 0.3, Math.sin(a + (Math.random() - 0.5) * 0.5) * j * 2.1)), 0.15), q0 = q; later(j, () => { line(dim, "volt_seg", q0, n, { w: 0.55 }); line(dim, "volt_after", q0, n, { w: 0.5 }, true); if (j === 3) { fx(dim, "volt_star", n, {}, true); } }); q = n; } } fx(dim, "volt_ring", g, { rad: 6.5 }); beats(3, 4, () => fx(dim, "volt_creep", g, { rad: 5 }, true)); blast(p, g, 6.5, (e, q, w) => { later(2, () => shockHit(p, e, 7, w)); }); });
  },
};

export const frost = {
  name: "Ice", rarity: "common", tip: ["Ice shards", "Frost breath", "Freeze ground"], cost: { tap: 7, start: 5, hold: 0.5, sneak: 24 }, cd: { tap: 8, sneak: 70 },
  tap(p, s) {
    const dim = p.dimension, d0 = p.getViewDirection(); pose(p, "player.frost_flick"); fx(dim, "frost_draw", hand(p)); fx(dim, "frost_palm", hand(p), { k: 0.8 }); sound(dim, "frost.form", p.location, 1.1);
    beats(3, 2, (i) => later(2, () => { const d = norm(add(p.getViewDirection(), right(d0), (i - 1) * 0.05)), a = add(hand(p, 1 - i * 0.6), v3(0, 0.1 * i, 0)); sound(dim, "frost.throw", a, 0.95 + i * 0.1); fx(dim, "frost_palm", a, { k: 0.5 }); shot(p, { from: a, d, speed: 1.9, range: 24, r: 0.7, step: (at, n, v) => { fx(dim, "frost_spear", at, dir(v)); fx(dim, "frost_trail", at, {}, true); }, hit: (at, e, v) => { fx(dim, "frost_hit", at); fx(dim, "frost_break", at); sound(dim, "frost.break", at, 1 + Math.random() * 0.2); if (e) { strike(p, e, 3, "frost", v, 0.3); chill(e, dim, s); } } }); }));
  },
  start(p, s) { holdPose(p, "player.frost_breath"); sound(p.dimension, "frost.form", p.location, 0.8); },
  hold(p, s, t) {
    const dim = p.dimension, d = p.getViewDirection(), a = hand(p, 0, 0.9); if (t < 4) { fx(dim, "frost_draw", a); return; } fx(dim, "frost_palm", a, { k: 1 }); fx(dim, "frost_stream", a, dir(d)); fx(dim, "frost_flakes", a, dir(d)); if (t % 2 === 0) fx(dim, "frost_darts", a, dir(d), true); if ((t - 4) % 20 === 0) sound(dim, "frost.stream", p.location);
    if (t % 4 === 0) for (const e of inFront(p, 9, 0.86)) { hurt(e, 1.5, p, "frost"); push(e, d, 0.12, 0.02); chill(e, dim, s); fx(dim, "frost_crust", e.location); }
    if (t % 6 === 0) { const L = look(p, 9); if (L.hit) { if (L.face === "Up") fx(dim, "frost_floor", add(L.at, v3(0, 0.04 + Math.random() * 0.01, 0)), { rad: 1.1 }, true); fx(dim, "frost_hit", L.at, {}, true); } }
  },
  end(p, s, t = 0) { const dim = p.dimension; pose(p, "player.frost_off"); fx(dim, "frost_trail", hand(p, 0)); fx(dim, "frost_fog", feet(p), { rad: 0.8 }, true); sound(dim, "frost.break", p.location, 1.5, 0.5); },
  sneak(p, s) { // a wave of ice runs out from the feet and holds whoever stands in it
    const dim = p.dimension, g = floorAt(dim, p.location); pose(p, "player.frost_stomp"); sound(dim, "frost.form", p.location, 0.7); fx(dim, "frost_draw", feet(p, 0.8));
    later(6, () => { sound(dim, "frost.freeze", g); shake(dim, g, 0.3, 0.3, 14); fx(dim, "frost_ring", g, { rad: 6 }); fx(dim, "frost_fog", g, { rad: 3 }); fx(dim, "frost_floor", g, { rad: 2 });
      for (let r = 1; r <= 3; r++) later(r * 2, () => { const n = 3 + r * 3; for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + r, at = floorAt(dim, add(g, v3(Math.cos(a) * r * 1.9, 0.3, Math.sin(a) * r * 1.9)), 0.04 + (i % 3) * 0.006); fx(dim, "frost_floor", at, { rad: 1.2 }); fx(dim, "frost_spike", at, {}, i % 2 === 1); if (i % 3 === 0) fx(dim, "frost_fog", at, { rad: 0.8 }, true); } });
      blast(p, g, 6.5, (e, q, w) => later(Math.round((1 - q) * 6), () => { strike(p, e, 6, "frost", w, 0.1, 0.1); freeze(p, e, 70); })); });
  },
};
function chill(e, dim, s) { slowmo(e, 50, 1); const c = (s.chill ??= {}); c[e.id] = (now() - (c[e.id + "t"] ?? -99) < 60 ? c[e.id] : 0) + 1; c[e.id + "t"] = now(); }
function freeze(p, e, t) { const dim = e.dimension; slowmo(e, t, 9); sound(dim, "frost.freeze", e.location, 1.3); beats(Math.floor(t / 14), 14, () => alive(e) && fx(dim, "frost_crust", e.location)); later(t, () => { if (!alive(e)) return; fx(dim, "frost_break", mid(e, 1)); fx(dim, "frost_hit", mid(e, 1)); sound(dim, "frost.break", e.location); hurt(e, 4, p, "frost"); }); }

export const flame = {
  name: "Fire", rarity: "common", tip: ["Fireball", "Flame stream", "Fire ring"], cost: { tap: 9, start: 5, hold: 0.6, sneak: 24 }, cd: { tap: 12, sneak: 70 },
  tap(p, s) {
    const dim = p.dimension; pose(p, "player.flame_throw"); sound(dim, "flame.light", p.location, 1.1); beats(5, 1, (i) => { const a = hand(p, 1, 0.5); fx(dim, "flame_orb", a, { k: 0.2 + i * 0.12 }); fx(dim, "flame_hand", a); }); fx(dim, "flame_charge", hand(p, 1, 0.5));
    later(5, () => { const d = p.getViewDirection(); sound(dim, "flame.throw", p.location); shot(p, { from: hand(p), d: norm(add(d, v3(0, 0.05, 0))), speed: 1.35, drop: 0.018, range: 26, r: 0.85, step: (at) => { fx(dim, "flame_orb", at, { k: 0.75 }); fx(dim, "flame_tail", at); fx(dim, "flame_glow", at, {}, true); fx(dim, "flame_hand", at, {}, true); }, hit: (at, e, v, h) => boom(p, at, 3.2, 8, e) }); });
  },
  start(p, s) { holdPose(p, "player.flame_stream"); sound(p.dimension, "flame.light", p.location); },
  hold(p, s, t) {
    const dim = p.dimension, d = p.getViewDirection(); for (const i of [-1, 1]) fx(dim, "flame_hand", hand(p, i, 0.6)); if (t < 4) return; const a = hand(p, 0, 0.95); fx(dim, "flame_stream", a, dir(d)); if (t % 2 === 0) fx(dim, "flame_roll", a, dir(d)); if (t % 3 === 0) fx(dim, "flame_glow", add(a, d, 0.6), {}, true); if ((t - 4) % 20 === 0) sound(dim, "flame.stream", p.location);
    if (t % 4 === 0) for (const e of inFront(p, 8.5, 0.87)) { hurt(e, 2.5, p, "flame"); attempt(() => e.setOnFire(5, true)); push(e, d, 0.15, 0.03); fx(dim, "flame_wall", e.location, {}, true); }
    if (t % 5 === 0) { const L = look(p, 8.5); if (L.hit) { fx(dim, "flame_boomlet", L.at); if (L.face === "Up") fx(dim, "flame_char", add(L.at, v3(0, 0.04 + Math.random() * 0.01, 0)), {}, true); } }
  },
  end(p, s, t = 0) { const dim = p.dimension; pose(p, "player.flame_off"); sound(dim, "flame.out", p.location); for (const i of [-1, 1]) { fx(dim, "flame_tail", hand(p, i, 0.6)); fx(dim, "flame_cinders", hand(p, i, 0.6), {}, true); } },
  sneak(p, s) { // a ring of fire that rolls outward and leaves a burning circle
    const dim = p.dimension, g = floorAt(dim, p.location), R = 5; pose(p, "player.flame_ring"); sound(dim, "flame.light", p.location, 0.7); fx(dim, "flame_charge", feet(p, 1)); fx(dim, "flame_aura", p.location);
    later(6, () => { sound(dim, "flame.boom", g, 0.85); shake(dim, g, 0.4, 0.35, 16); fx(dim, "flame_flash", add(g, v3(0, 0.8, 0))); fx(dim, "flame_cinders", add(g, v3(0, 0.5, 0)));
      for (let r = 1; r <= 4; r++) later(r * 2 - 2, () => { const n = 4 + r * 2; for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + r * 0.4, at = floorAt(dim, add(g, v3(Math.cos(a) * r * R * 0.25, 0.3, Math.sin(a) * r * R * 0.25))); fx(dim, "flame_lick", at, {}, i % 3 === 2); if (i % 3 === 0) fx(dim, "flame_char", at, {}, true); } });
      blast(p, g, R + 0.8, (e, q, w) => later(Math.round((1 - q) * 8), () => { strike(p, e, 8, "flame", w, 1.3, 0.4); attempt(() => e.setOnFire(6, true)); }));
      beats(8, 6, (b) => { for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283 + b * 0.31, at = floorAt(dim, add(g, v3(Math.cos(a) * R, 0.3, Math.sin(a) * R))); fx(dim, "flame_wall", at, {}, i % 2 === 1); } for (const e of around(dim, g, R + 1, p)) if (Math.abs(Math.hypot(e.location.x - g.x, e.location.z - g.z) - R) < 1.1) { hurt(e, 2, p, "flame"); attempt(() => e.setOnFire(3, true)); } }); });
  },
};
function boom(p, at, r, n, direct) { const dim = p.dimension; fx(dim, "flame_flash", at); fx(dim, "flame_boom", at); fx(dim, "flame_cinders", at); fx(dim, "flame_glow", at); later(2, () => fx(dim, "flame_boom", add(at, v3(0, 0.6, 0)), {}, true)); const g = floorAt(dim, at); if (at.y - g.y < 1.6) { fx(dim, "flame_char", g); beats(4, 6, () => fx(dim, "flame_wall", g, {}, true)); } sound(dim, "flame.boom", at); shake(dim, at, 0.4, 0.3, 14); blast(p, at, r, (e, q, w) => { strike(p, e, direct === e ? n : n * 0.6, "flame", w, 1, 0.35); attempt(() => e.setOnFire(4, true)); }); }

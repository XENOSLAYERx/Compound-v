// Bare hands: a three-hit combo, an air kick, a guard that turns into a counter, a dodge and a throw. No serum needed.
import { alive, add, around, attempt, beats, blast, chest, clear, dir, dist, dot, feet, front, fx, go, hurt, inFront, later, level, mid, mul, norm, now, push, right, shake, sound, strike, sub, v3 } from "./kit.js";
import { ding, holdPose, pose } from "../lib.js";
const WINDOW = 7;                                             // a guard raised this many ticks before the blow lands turns it round
const grab = (p) => inFront(p, 2.6, 0.45).find((e) => e.typeId !== "hh:dummy" && !e.typeId.startsWith("hh:vehicle_"));
function blow(p, e, n, how, at, big) {
  const dim = p.dimension, d = level(p.getViewDirection()); fx(dim, big ? "brawl_heavy" : "brawl_hit", at); fx(dim, "brawl_stars", at); fx(dim, "brawl_dust", e.location); beats(3, 2, () => alive(e) && fx(dim, "brawl_stars", mid(e, 1.9), {}, true)); if (big) fx(dim, "brawl_sparks", at); sound(dim, big ? "combat.heavy" : "combat.hit", at, 0.92 + Math.random() * 0.18); strike(p, e, n, how, d, big ? 1.5 : 0.35, big ? 0.35 : 0.08); shake(dim, at, big ? 0.45 : 0.16, big ? 0.22 : 0.1, 7);
}
export const fists = {
  name: "Bare Hands", rarity: "common", tip: ["Combo, kick in the air", "Block, then counter", "Dodge, or throw if close"], cost: { tap: 0, start: 0, hold: 0.1, sneak: 6 }, cd: { tap: 5, sneak: 16 },
  tap(p, s) {
    const dim = p.dimension, d = p.getViewDirection();
    if (!p.isOnGround && p.getVelocity().y < 0.3 && !p.isInWater) {   // aerial: the kick carries you into them
      pose(p, "player.air_kick"); sound(dim, "combat.swing", p.location, 0.8); go(p, d, 0.7, 0.12); fx(dim, "brawl_dodge", p.location, dir(d)); later(4, () => { if (!alive(p)) return; const L = inFront(p, 3.4, 0.35); for (const e of L.slice(0, 3)) blow(p, e, 7, "kick", mid(e, 1.1), true); if (L.length) attempt(() => p.applyKnockback({ x: 0, z: 0 }, 0.34)); }); return;
    }
    if (p.isSprinting) { pose(p, "player.heavy"); go(p, d, 0.9, 0.06); fx(dim, "brawl_dust", feet(p)); return void later(6, () => alive(p) && this.land(p, 8, true, 3.6)); }
    s.combo = now() - (s.comboAt ?? -99) < 24 ? (s.combo + 1) % 3 : 0; s.comboAt = now(); const n = s.combo; pose(p, "player.light_" + (n + 1)); sound(dim, "combat.swing", p.location, 1 + n * 0.12); fx(dim, "brawl_swipe", front(p, 1.3, 1.3), { spin: [-25, 25, 90][n] }); fx(dim, "brawl_dust", feet(p), {}, true); if (n === 2) fx(dim, "brawl_sparks", front(p, 1.5, 1.3)); later(n === 2 ? 3 : 2, () => alive(p) && this.land(p, [3, 3, 6][n], n === 2, 3.1));
  },
  land(p, n, big, reach) { const e = inFront(p, reach, 0.5)[0]; if (!e) return; blow(p, e, n, "fist", add(mid(e, 1.25), mul(level(p.getViewDirection()), -0.35)), big); if (big) for (const q of around(p.dimension, e.location, 1.8, p)) if (q.id !== e.id) blow(p, q, 3, "fist", mid(q, 1.2)); },
  start(p, s) { s.block = now(); s.turned = 0; holdPose(p, "player.guard"); ding(p, "combat.dodge", 1.6, 0.4); fx(p.dimension, "brawl_guard", front(p, 0.8, 1.35)); },
  hold(p, s, t) { if (t % 40 === 30) holdPose(p, "player.guard"); if (t % 10 === 0) p.addEffect("slowness", 12, { amplifier: 1, showParticles: false }); },
  end(p, s, t = 0) { const hit = s.turned && now() - s.turned < 14; s.block = null; if (!hit) return void pose(p, "player.none"); this.counter(p); },
  counter(p, e) { const dim = p.dimension; pose(p, "player.counter"); sound(dim, "combat.counter", p.location); later(4, () => { if (!alive(p)) return; const q = alive(e) ? e : inFront(p, 4, 0.3)[0]; if (!q) return; blow(p, q, 9, "counter", mid(q, 1.2), true); fx(dim, "brawl_clash", mid(q, 1.2)); attempt(() => q.addEffect("slowness", 40, { amplifier: 3, showParticles: false })); }); },
  /** Called from the hurt event, before the damage lands: returns what is left of it. */
  blocked(p, s, n, by) {
    const o = alive(by) ? norm(sub(by.location, p.location)) : null; if (o && dot(norm(v3(o.x, 0, o.z)), level(p.getViewDirection())) < -0.1) return n; const sharp = now() - s.block <= WINDOW; s.turned = now();
    later(1, () => { if (!alive(p)) return; const at = front(p, 0.9, 1.3); fx(p.dimension, sharp ? "brawl_clash" : "brawl_guard", at); fx(p.dimension, "brawl_sparks", at); sound(p.dimension, sharp ? "combat.counter" : "combat.block", p.location, sharp ? 1.15 : 1); shake(p.dimension, at, sharp ? 0.4 : 0.2, 0.15, 5); if (sharp) this.counter(p, by); else if (alive(by)) push(by, sub(by.location, p.location), 0.4, 0.05); }); return sharp ? 0 : n * 0.2;
  },
  sneak(p, s) {
    const dim = p.dimension, e = grab(p); if (e) return this.toss(p, e);
    const v = p.getVelocity(), m = Math.hypot(v.x, v.z) > 0.05 ? norm(v3(v.x, 0, v.z)) : mul(level(p.getViewDirection()), -1); s.roll = now() + 9; pose(p, "player.dodge"); go(p, m, 1.25, 0.08); sound(dim, "combat.dodge", p.location); fx(dim, "brawl_dodge", p.location, dir(m)); fx(dim, "brawl_dust", feet(p)); for (let i = 1; i < 5; i++) later(i * 2, () => alive(p) && fx(dim, "brawl_dust", feet(p), {}, true));
  },
  toss(p, e) {
    const dim = p.dimension; pose(p, "player.throw"); sound(dim, "captive.drag", p.location, 1.3); const d = level(p.getViewDirection());
    for (let i = 0; i < 6; i++) later(i, () => alive(e) && alive(p) && attempt(() => e.teleport(add(add(p.location, level(p.getViewDirection()), 1.2), v3(0, 0.1 + i * 0.12, 0)))));
    later(7, () => { if (!alive(e) || !alive(p)) return; const f = level(p.getViewDirection()); push(e, f, 2.3, 0.45); sound(dim, "combat.swing", p.location, 0.7); fx(dim, "brawl_swipe", front(p, 1.2, 1.2), { spin: 0 }); let was = e.location; for (let i = 2; i < 16; i++) later(i, () => { if (!alive(e) || was === null) return; const l = e.location; fx(dim, "brawl_dodge", l, dir(f), true); if (i > 4 && (e.isOnGround || dist(l, was) < 0.12)) { was = null; fx(dim, "brawl_dust", l); fx(dim, "brawl_heavy", mid(e, 0.5)); sound(dim, "combat.heavy", l, 0.8); hurt(e, 8, p, "throw"); for (const q of around(dim, l, 1.8, p)) if (q.id !== e.id) strike(p, q, 5, "throw", f, 1, 0.3); return; } was = l; }); });
  },
};

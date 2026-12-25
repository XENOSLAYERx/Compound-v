// CIRCUIT. Tag targets, then close the loop through all of them.
import { add, aim, alive, around, attempt, dist, dir, fx, hand, holdPose, hurt, line, look, mid, now, pose, shake, sound, sub, push, v3, norm } from "../lib.js";

const MAX = 5, live = (s) => (s.tags = (s.tags ?? []).filter((t) => alive(t.e) && now() - t.at < 260));
export function arc(dim, a, b, w = 1) { line(dim, "circuit_arc", a, b, { w }); }
export const circuit = {
  icon: 3, name: "Circuit", hint: "Tap: tag  Hold: charge, release to close  Sneak: ground out",
  bar: (s) => Math.min(1, (s.charge ?? 0) / 30),
  pips: (s) => [live(s).length, MAX],
  note: () => "",
  tap(p, s) {
    if (s.cool > now()) return; s.cool = now() + 5; const dim = p.dimension, tags = live(s), marked = new Set(tags.map((t) => t.e.id)); let e = aim(p, 20, 0.92); pose(p, "player.circuit_tag"); fx(dim, "circuit_finger", hand(p));
    if (e && marked.has(e.id)) e = around(dim, e.location, 6, p).find((o) => !marked.has(o.id)) ?? e;
    if (!e) { arc(dim, hand(p), look(p, 8).at, 0.6); return sound(dim, "circuit.tag", p.location, 0.7, 0.6); }
    arc(dim, hand(p), mid(e, 1), 0.7); sound(dim, "circuit.tag", e.location, 1 + tags.length * 0.12); hurt(e, 2, p, "circuit"); if (!marked.has(e.id)) { if (tags.length >= MAX) tags.shift(); tags.push({ e, at: now() }); } fx(dim, "circuit_node", mid(e, 1.1));
  },
  start(p) { holdPose(p, "player.circuit_charge"); sound(p.dimension, "circuit.charge", p.location); },
  hold(p, s, t) { s.charge = Math.min(30, t); const dim = p.dimension; if (t % 4 === 0) { fx(dim, "circuit_sparks", hand(p, t % 8 ? 1 : -1, 0.4), {}, true); arc(dim, hand(p, 1, 0.3), hand(p, -1, 0.3), 0.4); } if (t % 10 === 0) for (const g of live(s)) fx(dim, "circuit_creep", mid(g.e, 0.8), {}, true); if (t === 30) sound(dim, "ui.ready", p.location); },
  end(p, s, t) {
    const dim = p.dimension, tags = live(s), k = Math.min(1, t / 30); s.charge = 0; pose(p, "player.circuit_close"); if (!tags.length) return sound(dim, "circuit.zap", p.location, 0.7, 0.6);
    const pts = [hand(p), ...tags.map((g) => mid(g.e, 1)), hand(p, -1)], dmg = 4 + 4 * k + tags.length * (1.5 + 2.5 * k); s.tags = [];
    // the current visibly travels from one tag to the next, then the whole loop lights at once
    for (let i = 1; i < pts.length; i++) s.later(i, () => { arc(dim, pts[i - 1], pts[i]); if (i < pts.length - 1) sound(dim, "circuit.zap", pts[i], 1 + i * 0.1, 0.7); });
    s.later(pts.length, () => { sound(dim, "circuit.close", p.location); shake(dim, p.location, 0.2 + tags.length * 0.07, 0.3, 18); for (let i = 1; i < pts.length; i++) arc(dim, pts[i - 1], pts[i], 1.6); for (const g of tags) if (alive(g.e)) { fx(dim, "circuit_flash", mid(g.e, 1)); fx(dim, "circuit_ozone", mid(g.e, 1.4), {}, true); hurt(g.e, dmg, p, "circuit"); attempt(() => g.e.addEffect("slowness", 40, { amplifier: 3, showParticles: false })); } });
  },
  sneak(p, s) {
    if (s.cool > now()) return; s.cool = now() + 30; const dim = p.dimension, at = p.location; pose(p, "player.pile_slam"); sound(dim, "circuit.zap", at, 0.6); fx(dim, "circuit_flash", add(at, v3(0, 0.4, 0)));
    for (let i = 0; i < 6; i++) { const a = (i * Math.PI) / 3 + Math.random() * 0.5; arc(dim, add(at, v3(0, 0.2, 0)), add(at, v3(Math.cos(a) * 4, 0.15, Math.sin(a) * 4)), 0.8); }
    for (const e of around(dim, at, 5, p)) { hurt(e, 5, p, "circuit"); push(e, sub(e.location, at), 0.9, 0.3); fx(dim, "circuit_sparks", mid(e, 1)); attempt(() => e.addEffect("slowness", 30, { amplifier: 4, showParticles: false })); } s.tags = [];
  },
  tick(p, s) { if (now() % 14 === 0) for (const t of live(s)) fx(p.dimension, "circuit_node", mid(t.e, 1.1), {}, true); },
};

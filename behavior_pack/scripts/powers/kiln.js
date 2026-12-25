// KILN. Build heat, pour it out, vent before it cracks you.
import { BlockPermutation } from "@minecraft/server";
import { add, around, attempt, dir, dist, dot, fx, ground, hand, hurt, isAir, line, look, mid, norm, now, pose, holdPose, push, shake, sound, sub, v3, worldQuality, clear, clamp } from "../lib.js";

const RANGE = 14, crusts = [];
const heat = (s) => (s.heat ??= 0);
export const kiln = {
  icon: 0, name: "Kiln", hint: "Tap: ember  Hold: pour  Sneak: vent",
  bar: (s) => heat(s) / 100,
  note: (s) => (s.cracked > now() ? "§cCRACKED" : heat(s) > 80 ? "§6VENT!" : ""),
  tap(p, s) {
    if (s.cracked > now()) return;
    const d = p.getViewDirection(), a = hand(p), L = look(p, 18); s.heat = clamp(heat(s) + 7, 0, 100);
    pose(p, "player.circuit_tag"); sound(p.dimension, "kiln.light", p.location, 1.4, 0.7);
    // an ember: three short steps along the aim, so it reads as thrown and not instant
    let hit = false; const steps = 6, total = dist(a, L.at);
    for (let i = 1; i <= steps; i++) s.later(i, () => {
      if (hit) return; const at = add(a, d, (total * i) / steps); fx(p.dimension, "kiln_drip", at, dir(d));
      const e = around(p.dimension, at, 1.7, p)[0];
      if (e || i === steps) { hit = true; fx(p.dimension, "kiln_scorch", at, dir(d)); fx(p.dimension, "kiln_sparks", at, dir(d)); if (e) { hurt(e, 4, p, "kiln"); attempt(() => e.setOnFire(3, true)); } else crust(p, at, 1); }
    });
  },
  start(p, s) { if (s.cracked > now()) return false; s.pour = 0; holdPose(p, "player.kiln_charge"); sound(p.dimension, "kiln.charge", p.location); },
  hold(p, s, t) {
    const dim = p.dimension, a = hand(p, 1), b = hand(p, -1);
    if (t < 12) { s.heat = clamp(heat(s) + 1.2, 0, 100); if (t % 3 === 0) { fx(dim, "kiln_gather", add(mid(p, 1.2), p.getViewDirection(), 0.8)); fx(dim, "kiln_palm", a, { heat: t / 12 }); fx(dim, "kiln_palm", b, { heat: t / 12 }); } return; }
    if (t === 12) { holdPose(p, "player.kiln_beam"); sound(dim, "kiln.light", p.location); shake(dim, p.location, 0.12, 0.2, 6); }
    if ((t - 12) % 16 === 0) sound(dim, "kiln.pour", p.location, 1, 0.9);
    s.heat = clamp(heat(s) + 0.75, 0, 100);
    const d = p.getViewDirection(), from = add(add(p.getHeadLocation(), v3(0, -0.45, 0)), d, 0.8), L = look(p, RANGE); let end = L.at;
    const foes = around(dim, add(from, d, RANGE / 2), RANGE / 2 + 2, p).map((e) => ({ e, to: sub(mid(e, 0.9), from) })).map((o) => ({ ...o, along: dot(o.to, d) })).filter((o) => o.along > 0 && o.along < dist(from, end) + 0.6 && dist(add(from, d, o.along), mid(o.e, 0.9)) < 1.15);
    if (t % 2 === 0) { line(dim, "kiln_edge", from, end); line(dim, "kiln_core", from, end); fx(dim, "kiln_scorch", end, dir(d)); if (t % 4 === 0) { fx(dim, "kiln_sparks", end, dir(d), true); fx(dim, "kiln_smoke", end, {}, true); } }
    if (t % 5 === 0) for (const { e } of foes) { hurt(e, 3 + heat(s) / 25, p, "kiln"); attempt(() => e.setOnFire(4, true)); fx(dim, "kiln_scorch", mid(e, 1), dir(d)); }
    if (L.hit && t % 6 === 0) crust(p, L.at, 1);
    if (heat(s) >= 100) { crack(p, s); return false; }
  },
  end(p, s, t) { if (t > 12) { pose(p, "player.kiln_vent"); fx(p.dimension, "kiln_smoke", hand(p), {}, true); } },
  sneak(p, s) {
    const dim = p.dimension, h = heat(s);
    if (h < 12) return fx(dim, "kiln_smoke", hand(p));
    const d = p.getViewDirection(), k = h / 100; pose(p, "player.kiln_vent"); sound(dim, "kiln.vent", p.location, 1.2 - k * 0.4); shake(dim, p.location, 0.15 + k * 0.4, 0.3);
    const from = add(mid(p, 1.1), d, 0.6); fx(dim, "kiln_vent", from, dir(d)); fx(dim, "kiln_vent", from, dir(norm(add(d, v3(0, 0.35, 0)))), true);
    for (const e of around(dim, mid(p, 1), 3 + 5 * k, p)) { const to = sub(mid(e, 1), from); if (dot(norm(to), d) < 0.35 || !clear(dim, from, mid(e, 1))) continue; hurt(e, 3 + 11 * k, p, "kiln"); push(e, to, 1 + 2.2 * k, 0.25 + 0.2 * k); }
    s.heat = 0; s.cracked = 0;
  },
  tick(p, s) { if (!s.held && heat(s) > 0 && now() % 4 === 0) s.heat = Math.max(0, s.heat - 1.1); if (heat(s) > 70 && now() % 10 === 0) fx(p.dimension, "kiln_palm", hand(p), { heat: heat(s) / 100 }); },
};
function crack(p, s) {
  s.cracked = now() + 70; s.heat = 55; const dim = p.dimension; sound(dim, "kiln.crack", p.location); shake(dim, p.location, 0.5, 0.4, 8);
  fx(dim, "kiln_vent", mid(p, 1), dir(v3(0, 1, 0))); attempt(() => p.applyDamage(4)); attempt(() => p.addEffect("slowness", 50, { amplifier: 1, showParticles: false })); pose(p, "player.wilt");
}
/** Cooling slag left where the pour lands. It only ever fills empty air and always cleans itself up. */
export function crust(p, at) {
  const dim = p.dimension, cap = worldQuality(dim, at).slag, y = ground(dim, add(at, v3(0, 0.4, 0)), 3), q = v3(Math.floor(at.x), Math.floor(y + 0.01), Math.floor(at.z));
  if (!isAir(dim, q) || crusts.some((c) => c.x === q.x && c.y === q.y && c.z === q.z)) return;
  if (!attempt(() => dim.getBlock(add(q, v3(0, -1, 0)))?.isSolid, false)) return;
  while (crusts.length >= cap) drop(crusts[0]);
  attempt(() => { dim.setBlockType(q, "hh:slag"); crusts.push({ ...q, dim, born: now(), cool: false }); });
}
function drop(c) { const i = crusts.indexOf(c); if (i >= 0) crusts.splice(i, 1); attempt(() => { const b = c.dim.getBlock(c); if (b?.typeId === "hh:slag") b.setType("minecraft:air"); }); }
export function coolSlag() {
  for (const c of [...crusts]) {
    const age = now() - c.born;
    if (!c.cool && age > 60) { c.cool = true; attempt(() => { const b = c.dim.getBlock(c); if (b?.typeId === "hh:slag") b.setPermutation(BlockPermutation.resolve("hh:slag", { "hh:cool": true })); }); fx(c.dim, "kiln_smoke", add(c, v3(0.5, 0.3, 0.5)), {}, true); }
    else if (!c.cool) for (const e of around(c.dim, add(c, v3(0.5, 0.2, 0.5)), 0.9)) attempt(() => e.setOnFire(2, true));
    if (age > 150) drop(c);
  }
}
export const clearSlag = () => [...crusts].forEach(drop);

// The three serums, from uncorking to the reveal: what each one does to a person, for how long, and what it costs them.
import { system, world, EasingType, HudElement, InputPermissionCategory, InputButton, ButtonState } from "@minecraft/server";
import { add, alive, attempt, clamp, ding, fx, give, has, holding, later, mid, mul, norm, now, pick, pose, prefs, push, shake, sound, take, title, v3 } from "./lib.js";
import { POWERS, RARITY, glyph, hint, hudPart, meter, onPay, powerOf, reset, st } from "./powers/index.js";

export const SAPS = { perennial: { name: "Compound X", rgb: [1, 0.65, 0.18], col: "§6", line: "It means to stay." }, wildtype: { name: "Compound X Wild", rgb: [1, 0.29, 0.67], col: "§d", line: "It has its own ideas." }, daylily: { name: "Compound X Flash", rgb: [1, 0.5, 0.4], col: "§c", line: "Four minutes. Go." } };
export const FLASH = 4 * 60 * 20, SLOTS = 5;
/** Ten ways Wild can go. `fx` are standing effects; the rest are read by the energy, damage and surge rules below. */
export const MUTATIONS = {
  spring: { name: "Spring heels", good: true, text: "you jump higher", fx: [["jump_boost", 1]] },
  hide: { name: "Bark hide", good: true, text: "your skin is tougher", fx: [["resistance", 0]] },
  eyes: { name: "Lamp eyes", good: true, text: "you see in the dark", fx: [["night_vision", 0]] },
  over: { name: "Overgrowth", good: true, text: "energy returns 40% faster", regen: 1.4 },
  echo: { name: "Quick bloom", good: true, text: "powers are ready 30% sooner", cool: 0.7 },
  lead: { name: "Lead soles", good: false, text: "you are slower on your feet", fx: [["slowness", 0]] },
  gut: { name: "Furnace gut", good: false, text: "you are always hungry", fx: [["hunger", 0]] },
  leak: { name: "Slow leak", good: false, text: "energy returns 30% slower", regen: 0.7 },
  glass: { name: "Glass bones", good: false, text: "you take a quarter more damage", take: 1.25 },
  surge: { name: "Surges", good: false, text: "now and then a shock bursts out of you", surge: true },
};
const vars = (sap) => { const [r, g, b] = SAPS[sap].rgb; return { r, g, b }; };
export const record = (p) => attempt(() => JSON.parse(String(p.getDynamicProperty("hh:graft") ?? "{}")), {}) ?? {};
export const save = (p, r) => p.setDynamicProperty("hh:graft", JSON.stringify(r));
const HEX = { common: [0.9, 0.95, 1], rare: [0.35, 0.75, 1], epic: [0.85, 0.4, 1], legendary: [1, 0.72, 0.2] };

// ---- odds -------------------------------------------------------------------------------------------------------------
/** Real chances for this player: tiers with nothing left to give hand their share to the others. */
export function odds(p) {
  const own = record(p).powers ?? [], o = {}; let sum = 0;
  for (const k in RARITY) { const left = Object.keys(POWERS).filter((q) => POWERS[q].rarity === k && !own.includes(q)); o[k] = { left, share: left.length ? RARITY[k].odds : 0 }; sum += o[k].share; }
  if (!sum) for (const k in RARITY) { o[k].left = Object.keys(POWERS).filter((q) => POWERS[q].rarity === k); sum += o[k].share = RARITY[k].odds; }
  for (const k in o) o[k].share = (o[k].share / sum) * 100; return o;
}
export function draw(p) { const o = odds(p); let n = Math.random() * 100; for (const k in o) if ((n -= o[k].share) < 0) return pick(o[k].left); return pick(Object.values(o).find((q) => q.left.length).left); }

// ---- using one on yourself ----------------------------------------------------------------------------------------------
/** From the item button. Returns false when the player is busy. */
export function selfInject(p, sap) { const s = st(p); if (s.scene || s.held) return false; if (attempt(() => p.getGameMode() !== "Creative", true) && !take(p, sap)) return false; inject(p, sap); return true; }
export function inject(p, sap, forced) {
  const r = record(p), id = forced ?? draw(p), mutation = sap === "wildtype" ? pick(Object.keys(MUTATIONS).filter((m) => m !== r.mutation)) : undefined; const first = !(r.seen ?? []).includes(sap);
  awaken(p, sap, id, mutation, first).then(() => attempt(() => settle(p, sap, id, mutation))); return id;
}
const drop = (p, id) => { const r = record(p); if (!(r.powers ?? []).includes(id)) for (const k of id === "morph" ? ["morph", "morph_beast", "morph_guise"] : [id]) take(p, k, 64); };
const dose = [];                                              // others who want to know: standing, the tutorial
export const onDose = (fn) => dose.push(fn);
function settle(p, sap, id, mutation) {
  if (!alive(p)) return; const r = record(p), s = st(p), P = POWERS[id]; r.seen = [...new Set([...(r.seen ?? []), sap])];
  if (sap === "daylily") {
    const t = world.getAbsoluteTime(); r.doses = (r.lastDose !== undefined && t - r.lastDose < 12000 ? r.doses ?? 0 : 0) + 1; r.lastDose = t;
    if (s.brief && s.brief.id !== id) drop(p, s.brief.id); s.brief = { id, until: now() + FLASH, doses: r.doses }; r.brief = id;
  } else {
    r.powers = [...(r.powers ?? []).filter((k) => k !== id), id];
    while (r.powers.length > SLOTS) { const old = r.powers.shift(); r.lost = old; const q = r.powers; save(p, r); if (!q.includes(old)) drop(p, old); p.sendMessage(`§7A body holds ${SLOTS} powers. ${POWERS[old].name} fades to make room.`); }
    if (mutation) { for (const [e] of MUTATIONS[r.mutation]?.fx ?? []) attempt(() => p.removeEffect(e)); r.mutation = mutation; }
  }
  save(p, r); hold(p, id); s.en = 100; const m = mutation && MUTATIONS[mutation], R = RARITY[P.rarity];
  p.sendMessage(`${SAPS[sap].col}${SAPS[sap].name}§r: ${R.col}${P.name}§r §8(${R.name})§r${sap === "daylily" ? " for four minutes" : ""}. §7${hint(P)}`); if (m) p.sendMessage(`${m.good ? "§aGood mutation" : "§cBad mutation"}§r, ${m.name}: ${m.text}.`);
  for (const f of dose) attempt(() => f(p, sap, id));
}
/** Puts a power item in the hotbar, in hand if the hand is free. */
export function hold(p, id) {
  if (["", "_beast", "_guise"].some((x) => has(p, id + x))) return; const inv = p.getComponent("minecraft:inventory").container; let n = -1; if (!inv.getItem(p.selectedSlotIndex)) n = p.selectedSlotIndex; else for (let i = 0; i < 9 && n < 0; i++) if (!inv.getItem(i)) n = i;
  give(p, id, { keep: true, lore: ["§r§7Tap: " + POWERS[id].tip[0], "§r§7Hold: " + POWERS[id].tip[1], "§r§7Sneak: " + POWERS[id].tip[2]] }); if (n >= 0) attempt(() => { for (let i = 9; i < inv.size; i++) if (inv.getItem(i)?.typeId === "hh:" + id) { inv.swapItems(i, n, inv); break; } if (inv.getItem(n)?.typeId === "hh:" + id) p.selectedSlotIndex = n; });
}

// ---- the awakening ------------------------------------------------------------------------------------------------------
const FORM = {   // each serum has its own way in, its own pulse and its own light
  perennial: { pose: "inject", at: 12, beat: [22, 18, 14], fade: [0.5, 0.26, 0.04], hum: 1 },
  wildtype: { pose: "inject_neck", at: 14, beat: [16, 21, 9, 13, 7], fade: [0.4, 0.05, 0.28], hum: 0.8 },
  daylily: { pose: "inject_thigh", at: 9, beat: [12, 10, 8], fade: [0.5, 0.14, 0.1], hum: 1.3 },
};
const SHOW = { heat: "heat_bloom", speed: "speed_burst", might: "might_air", tele: "tele_flash", volt: "volt_halo", air: "air_boom", veil: "veil_shards", sonic: "sonic_ring", ward: "ward_shatter", nova: "nova_shards", steel: "steel_plates", mend: "mend_bloom", phase: "phase_bits", morph: "morph_burst", sense: "sense_shards", grav: "grav_burst", twin: "twin_cards", frost: "frost_break", flame: "flame_boomlet", rift: "rift_flash" };
/** About eight seconds the first time and five after that. Sneak ends it at once; the player gets the power either way. */
export async function awaken(p, sap, id, mutation, full) {
  const s = st(p), dim = p.dimension, V = vars(sap), F = FORM[sap], P = POWERS[id], R = P.rarity, [rr, rg, rb] = HEX[R], RV = { r: rr, g: rg, b: rb }; s.scene = { skip: false, kind: "dose" }; const scene = s.scene, t0 = now();
  const wait = (t) => new Promise((ok) => { const end = now() + t, h = system.runInterval(() => { if (!alive(p) || scene.skip || now() >= end) { system.clearRun(h); ok(undefined); } }, 1); });
  const watch = system.runInterval(() => { if (!alive(p)) return system.clearRun(watch); if (now() - t0 > 12 && (p.isSneaking || attempt(() => p.inputInfo.getButtonState(InputButton.Sneak) === ButtonState.Pressed, false))) scene.skip = true; }, 1);
  const yaw = (p.getRotation().y * Math.PI) / 180, f = v3(-Math.sin(yaw), 0, Math.cos(yaw)), side = v3(-f.z, 0, f.x), c = (h = 1.2) => mid(p, h);
  const shot = (at, t, ease = EasingType.InOutSine) => attempt(() => p.camera.setCamera("minecraft:free", { location: at, facingEntity: p, ...(t ? { easeOptions: { easeTime: t, easeType: ease } } : {}) }));
  const room = (d) => { const h = attempt(() => dim.getBlockFromRay(c(), norm(d), { maxDistance: 5, includePassableBlocks: false })); return h ? Math.max(1.3, Math.hypot(h.block.location.x + 0.5 - p.location.x, h.block.location.z + 0.5 - p.location.z) - 1) : 4.2; };
  const fov = (v, t) => attempt(() => p.camera.setFov({ fov: v, easeOptions: { easeTime: t, easeType: EasingType.InOutSine } })), wash = (rgb, a, h, b) => prefs(p).flash && attempt(() => p.camera.fade({ fadeColor: { red: rgb[0], green: rgb[1], blue: rgb[2] }, fadeTime: { fadeInTime: a, holdTime: h, fadeOutTime: b } }));
  try {
    attempt(() => p.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, false)); attempt(() => p.onScreenDisplay.hideAllExcept([HudElement.TouchControls])); attempt(() => p.addEffect("resistance", 220, { amplifier: 4, showParticles: false })); attempt(() => p.clearVelocity?.());
    title(p, " ", full ? "§8Sneak to skip" : "", 30);
    // 1. The needle. Close on the arm, neck or leg.
    pose(p, "player." + F.pose); sound(dim, "sap.uncork", p.location); shot(add(add(c(sap === "daylily" ? 0.9 : 1.45), f, Math.min(1.5, room(f))), side, sap === "wildtype" ? -0.8 : 0.8)); await wait(F.at);
    sound(dim, "sap.inject", p.location); fx(dim, "inject_pop", c(sap === "daylily" ? 0.8 : 1.3), V); fx(dim, "inject_drip", c(sap === "daylily" ? 0.8 : 1.2), V); fov(48, 0.5); await wait(full ? 14 : 8);
    // 2. Heartbeats. The view swells and closes with each one, and the light in the veins runs further every time.
    for (const [i, gap] of F.beat.entries()) { if (scene.skip) break; ding(p, "sap.heartbeat", 0.9 + i * 0.12); fx(dim, "heartbeat", c(1.25), V); fx(dim, "vein_glow", p.location, V); fov(i % 2 ? 52 : 66 + i * 4, gap / 26); if (i === 1 || sap === "wildtype") wash(F.fade, 0.05, 0, 0.35); if (sap === "wildtype") { fx(dim, "wildtype_tears", p.location); shot(add(add(c(1.3), f, 1.6 + Math.random()), side, Math.random() * 2.4 - 1.2)); shake(dim, p.location, 0.25, 0.2, 5); } await wait(full ? gap : Math.ceil(gap * 0.55)); }
    // 3. It takes hold: the change itself, with the camera falling back.
    const far = Math.min(4.4, room(add(f, side, 0.6))); shot(add(add(add(c(), f, far), side, far * 0.55), v3(0, 0.6, 0)), full ? 1.9 : 0.9); fov(70, 1.2); pose(p, "player.awaken"); sound(dim, "sap.awaken", p.location, F.hum);
    if (sap === "perennial") { fx(dim, "perennial_swirl", p.location); fx(dim, "perennial_veins", p.location); } else if (sap === "wildtype") { fx(dim, "wildtype_magenta", p.location); fx(dim, "wildtype_teal", p.location); fx(dim, "wildtype_tears", p.location); } else fx(dim, "daylily_swirl", p.location);
    await wait(full ? 40 : 24);
    sound(dim, `sap.${sap}`, p.location); fx(dim, `${sap}_burst`, c()); shake(dim, p.location, 0.6, 0.5, 8); if (sap === "perennial") { fx(dim, "perennial_halo", add(p.location, v3(0, 0.1, 0))); fx(dim, "perennial_beam", p.location); } else if (sap === "wildtype") { fx(dim, "wildtype_shock", c()); sound(dim, "sap.surge", p.location); } else fx(dim, "daylily_bloom", c());
    // 4. The draw. Icons run past and slow down, then one stays.
    const ids = Object.keys(POWERS); let gap = 1.6; shot(add(add(p.location, f, Math.min(3.3, far)), v3(0, 0.45, 0)), 0.5, EasingType.OutCubic); fx(dim, "reveal_cards", c(1));
    while (!scene.skip && gap < (full ? 7 : 4.5)) { attempt(() => p.onScreenDisplay.setTitle(glyph(POWERS[pick(ids)].icon), { subtitle: " ", fadeInDuration: 0, stayDuration: 12, fadeOutDuration: 0 })); ding(p, "sap.tick", 0.7 + gap * 0.09, 0.7); await wait(Math.round(gap)); gap *= 1.17; }
    // 5. The reveal, bigger for a rarer power.
    const big = ["common", "rare", "epic", "legendary"].indexOf(R), m = mutation && MUTATIONS[mutation]; sound(dim, "reveal." + R, p.location); fx(dim, "reveal_rays", c(1.1), RV); fx(dim, "reveal_ring", add(p.location, v3(0, 0.08, 0)), RV); fx(dim, "reveal_stars", c(1.1), RV); if (big > 0) fx(dim, "reveal_dust", p.location, RV); if (big > 1) { fx(dim, "reveal_pillar", p.location, RV); shake(dim, p.location, 0.4 + big * 0.2, 0.6, 9); wash([rr, rg, rb], 0.05, 0.02, 0.5); }
    fx(dim, SHOW[id], c(1.1), { rad: 2.4, dx: f.x, dy: 0, dz: f.z, heat: 0.8 }); sound(dim, id + "." + CRY[id], p.location, 1, 0.8);
    title(p, `${glyph(P.icon)} ${RARITY[R].col}§l${P.name}`, `${RARITY[R].name}${m ? `   ${m.good ? "§a" : "§c"}${m.name}: ${m.text}` : `   §7${SAPS[sap].line}`}`, 56); await wait(full ? 62 : 40);
    if (full && !scene.skip) { shot(add(add(c(), f, -Math.min(2.4, room(mul(f, -1)))), v3(0, 0.6, 0)), 0.7); await wait(14); }
  } finally {
    system.clearRun(watch); s.scene = null; if (alive(p)) { if (scene.skip) title(p, `${glyph(P.icon)} ${RARITY[R].col}${P.name}`, RARITY[R].name, 40); free(p); }
  }
  return scene.skip;
}
const CRY = { heat: "open", speed: "set", might: "leap", tele: "catch", volt: "release", air: "lift", veil: "in", sonic: "shout", ward: "form", nova: "pop", steel: "lock", mend: "rise", phase: "shift", morph: "boil", sense: "focus", grav: "form", twin: "split", frost: "form", flame: "light", rift: "out" };
export function free(p) { attempt(() => p.camera.clear()); attempt(() => p.camera.setFov()); attempt(() => p.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, true)); attempt(() => p.onScreenDisplay.resetHudElementsVisibility()); }

// ---- wearing off, side effects, mutations -------------------------------------------------------------------------------
/** Flash runs out. Every dose within ten minutes of the last costs more. */
export function wilt(p) {
  const s = st(p), b = s.brief; if (!b) return; s.brief = null; const r = record(p), P = POWERS[b.id]; delete r.brief; save(p, r); if (s.held?.id === b.id) { if (s.held.on) attempt(() => P.end(p, s, 0)); s.held = null; } drop(p, b.id);
  pose(p, "player.wilt"); fx(p.dimension, "daylily_wilt", p.location); sound(p.dimension, "sap.wilt", p.location); attempt(() => p.camera.fade({ fadeColor: { red: 0.25, green: 0.05, blue: 0.03 }, fadeTime: { fadeInTime: 0.4, holdTime: 0.2, fadeOutTime: 1.4 } })); title(p, " ", `§c${P.name} wilts`, 30);
  const n = b.doses, t = 200 * n, bad = (e, a = 0, k = t) => attempt(() => p.addEffect(e, k, { amplifier: a, showParticles: false })); if (n > 1) { bad("weakness"); bad("slowness"); } if (n > 2) { bad("nausea", 0, 160); bad("hunger", 1); } if (n > 3) { bad("blindness", 0, 70); bad("slowness", 4, 60); shake(p.dimension, p.location, 0.6, 1, 4); for (let i = 0; i < 4; i++) later(i * 16, () => ding(p, "sap.heartbeat", 1.4 - i * 0.2)); }
  p.sendMessage(n > 1 ? `§cComedown, dose ${n} in a row§r: ${["", "", "weak and slow", "weak, slow, sick and starving", "you nearly pass out"][Math.min(4, n)]}. §7Ten minutes without Flash clears it.` : "§7The first dose is free of side effects. The next one within ten minutes is not.");
}
export function clearGrafts(p) { const r = record(p); for (const k of [...Object.keys(POWERS), "morph_beast", "morph_guise"]) take(p, k, 64); for (const [e] of MUTATIONS[r.mutation]?.fx ?? []) attempt(() => p.removeEffect(e)); st(p).brief = null; save(p, { seen: r.seen, xp: r.xp }); reset(p.id); }
export const owns = (p, id) => (record(p).powers ?? []).includes(id) || st(p).brief?.id === id;

export function initSaps() {
  onPay((p) => { const m = MUTATIONS[st(p).mutation]; return { cool: m?.cool ?? 1, regen: m?.regen ?? 1 }; });
  world.beforeEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity.typeId === "minecraft:player" && MUTATIONS[st(ev.hurtEntity).mutation]?.take) ev.damage *= 1.25; });
  world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => { if (initialSpawn) { const r = record(p); if (r.brief) { const id = r.brief; delete r.brief; save(p, r); drop(p, id); } st(p).scene = null; free(p); } });
  world.afterEvents.entityDie.subscribe(({ deadEntity: e }) => { if (e.typeId === "minecraft:player") attempt(() => st(e).brief && wilt(e)); }, { entityTypes: ["minecraft:player"] });
  system.runInterval(() => { for (const p of world.getAllPlayers()) attempt(() => {
    const s = st(p), b = s.brief, r = record(p), m = MUTATIONS[r.mutation]; s.mutation = r.mutation; if (s.scene) return;
    if (b) { const left = b.until - now(); if (left <= 0) wilt(p); else if (left < 400) { const k = left < 200 ? 20 : 40; if (now() % k < 20) { ding(p, "sap.heartbeat", 1.5 - left / 800, 0.6); fx(p.dimension, "daylily_wilt", p.location, {}, true); fx(p.dimension, "heartbeat", mid(p, 1.2), vars("daylily"), true); } } }
    if (!m) return; for (const [e, a] of m.fx ?? []) p.addEffect(e, e === "night_vision" ? 400 : 60, { amplifier: a, showParticles: false }); if (now() % 120 < 20) fx(p.dimension, "mutation_leak", p.location, {}, true);
    if (m.surge && Math.random() < 0.022) { const l = mid(p, 1); fx(p.dimension, "wildtype_shock", l); fx(p.dimension, "wildtype_burst", l); sound(p.dimension, "sap.surge", l); shake(p.dimension, l, 0.4, 0.3, 6); for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 4, excludeFamilies: ["hh_fx", "inanimate"] })) if (e.id !== p.id && e.typeId !== "minecraft:player") { push(e, v3(e.location.x - p.location.x, 0, e.location.z - p.location.z), 1.3, 0.35); attempt(() => e.applyDamage(3)); } }
  }); }, 20);
  hudPart((p) => { const b = st(p).brief; if (!b) return ""; const left = Math.max(0, b.until - now()), sec = Math.ceil(left / 20); return `${glyph("daylily")} ${meter(2, left / FLASH)} ${sec < 21 && now() % 10 < 5 ? "§c" : "§f"}${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}§r`; });
}

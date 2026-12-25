// "Arrivals": twelve seconds, five shots, the first time a player walks out into the city. Sneak skips it at any moment.
import { system, world, ButtonState, EasingType, HudElement, InputButton, InputPermissionCategory } from "@minecraft/server";
import { FEET, G, TD, TW, tileAt } from "./plan.js";
import { add, alive, attempt, ding, fx, later, mid, now, overworld, pick, pose, shake, sound, title, v3 } from "./lib.js";
import { anchor, at, builtAt, inLab, local } from "./world.js";
import { cityName } from "./world.js";
import { heroes, summon } from "./heroes.js";
import { gather } from "./people.js";
import { say } from "./talk.js";
import { st } from "./powers/index.js";
import { event } from "./events.js";
import { free } from "./saps.js";

export const watching = new Set();
export async function arrivals(p) {
  const s = st(p); if (s.scene || !anchor() || event()) return false; const l = local(p.location), lane = Math.round((l.x - 12) / TW) * TW, z = l.z, X = lane + 12; if (!builtAt(X, z - 20) || !builtAt(X, z + 20)) return false;
  const scene = (s.scene = { skip: false, kind: "film" }), t0 = now(), dim = p.dimension, home = p.location, W = (x, y, dz) => at(X + x, G + 1 + y, z + dz); watching.add(p.id);
  const wait = (t) => new Promise((ok) => { const end = now() + t, h = system.runInterval(() => { if (!alive(p) || scene.skip || now() >= end) { system.clearRun(h); ok(undefined); } }, 1); });
  const watch = system.runInterval(() => { if (!alive(p)) return system.clearRun(watch); if (now() - t0 > 10 && (p.isSneaking || attempt(() => p.inputInfo.getButtonState(InputButton.Sneak) === ButtonState.Pressed, false))) scene.skip = true; }, 1);
  const cam = (location, facingLocation, t, easeType = EasingType.InOutSine) => attempt(() => p.camera.setCamera("minecraft:free", { location, facingLocation, ...(t ? { easeOptions: { easeTime: t, easeType } } : {}) })), cut = () => attempt(() => p.camera.fade({ fadeTime: { fadeInTime: 0.12, holdTime: 0.05, fadeOutTime: 0.25 } }));
  try {
    attempt(() => p.inputPermissions.setPermissionCategory(InputPermissionCategory.Movement, false)); attempt(() => p.onScreenDisplay.hideAllExcept([HudElement.TouchControls])); attempt(() => p.addEffect("resistance", 400, { amplifier: 4, showParticles: false })); sound(dim, "story.sting", home); 
    // 1. Down from the rooftops to the middle of the avenue.
    cam(W(0, 46, -34), W(0, 20, 10)); await wait(2); cam(W(0, 24, -20), W(0, 8, 16), 3.4); title(p, `§l${cityName(p).name.toUpperCase()}`, "§7Being saved is a line item on your insurance", 46); await wait(66); if (scene.skip) return true;
    // 2. Tungsten, for the cameras.
    summon("tungsten", W(3, 0, 10), W(16, 30, 40)); gather(W(3, 0, 10), 24, 260, "cheer", 8); cam(W(-3, 1.1, 3.4), W(3, 9, 14), 1.1); await wait(34); cam(W(-1, 0.8, 5.2), W(3, 1.6, 10), 0.6, EasingType.OutCubic); await wait(20); title(p, " ", "§6Tungsten§r §7Grid Division, Halcyon Mutual", 36); const t = heroes().tungsten; if (t) say(t.e, "Yes. It's me.", 60); for (let i = 0; i < 4; i++) later(i * 9, () => fx(dim, "shutter", W(-4 + i * 2.4, 1.7, 7 + (i % 2)))); await wait(38); if (scene.skip) return true;
    // 3. Halyard, not for the cameras.
    cut(); await wait(3); summon("halyard", W(-4, 0, -9), W(-20, 26, -34)); cam(W(4, 1.5, -3), W(-6, 10, -14)); await wait(26); cam(W(1.5, 1.3, -5.4), W(-4, 1.5, -9), 0.7, EasingType.OutCubic); await wait(18); title(p, " ", "§6Halyard§r §7Harbor Division, Halcyon Mutual", 36); const h = heroes().halyard; if (h) { say(h.e, "Mind your heads!", 60); pose(h.e, "halyard.haul"); fx(dim, "tele_orbit", mid(h.e, 1.2), { rad: 1.4 }); } await wait(40); if (scene.skip) return true;
    // 4. And you.
    cut(); await wait(3); const y = (p.getRotation().y * Math.PI) / 180, f = v3(-Math.sin(y), 0, Math.cos(y)); cam(add(add(home, f, 3), v3(0, 1.2, 0)), add(home, v3(0, 1.5, 0))); await wait(2); cam(add(add(home, f, 2), v3(0, 1.7, 0)), add(home, v3(0, 1.6, 0)), 1.8); title(p, "§6§lHOTHOUSE", "§7Somebody grew all of this. Somebody can grow you.", 44); ding(p, "ui.title"); fx(dim, "reveal_dust", home, { r: 1, g: 0.65, b: 0.2 }); await wait(46);
  } finally { system.clearRun(watch); s.scene = null; watching.delete(p.id); if (alive(p)) { free(p); p.setDynamicProperty("hh:film", true); if (scene.skip) attempt(() => p.onScreenDisplay.setTitle(" ")); } }
  return true;
}
/** Plays by itself once per player, when they first stand on a pavement with nothing going on. */
const calm = new Map(); // checks in a row somebody has simply been standing on a pavement
export function initCinema() { system.runInterval(() => { if (!anchor()) return; for (const p of overworld().getPlayers()) attempt(() => { const n = calm.get(p.id) ?? 0; calm.set(p.id, 0); if (p.getDynamicProperty("hh:film") || inLab(p.location) || !p.isOnGround || p.getComponent("minecraft:riding")) return; const l = local(p.location); if (Math.abs(l.y - FEET) > 1.5 || !builtAt(l.x, l.z)) return; const x = ((l.x % TW) + TW) % TW; if (x > 60 && x < 100) return; calm.set(p.id, n + 1); if (n < 2) return; arrivals(p); }); }, 60); }

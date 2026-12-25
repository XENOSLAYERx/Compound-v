// The Casebook: go to a laboratory, travel to another city, take supplies, look after subjects, choose how much is on screen.
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { system, world } from "@minecraft/server";
import { QUALITY, alive, attempt, ding, dist, fx, give, has, later, mid, overworld, prefs, savePrefs, sound, title, v3 } from "./lib.js";
import { anchor, at, cityName, goTo, labs, startCity, stock, travel, unrollLab } from "./world.js";
import { FEET, G, city, cityOf, tileAt } from "./plan.js";
import { local } from "./world.js";
import { living } from "./subjects.js";

export async function casebook(p) {
  ding(p, "ui.select"); const L = labs(), here = anchor() ? cityName(p) : undefined, f = new ActionFormData().title("Casebook").body(here ? `§7You are in §f${here.name}` : "§7No city in this world yet"), go = [];
  const add = (t, i, fn) => { f.button(t, i && `textures/hh/ui/${i}`); go.push(fn); };
  add("§lMy laboratory§r\n§8Go there now", "labkit", () => toLab(p, L)); if (here) add("§lTravel§r\n§8Other cities", "permit", () => cities(p)); add("§lSupplies§r\n§8Saps and tools", "perennial", () => supplies(p)); add("§lSubjects§r\n§8Call them to you", "wildtype", () => subjects(p)); add("§lDetail§r\n§8Low, Medium or High", "casebook", () => settings(p));
  const r = await f.show(p); if (!r.canceled) go[r.selection]?.();
}
async function toLab(p, L) {
  if (!L.length) { p.sendMessage("§7You have no laboratory yet. Use the Laboratory Kit where you want one."); if (!has(p, "labkit")) give(p, "labkit"); return; }
  const f = new ActionFormData().title("My laboratory"); for (const l of L) f.button(l.name); f.button("Restock the cells here"); const r = L.length === 1 ? { selection: 0, canceled: false } : await f.show(p); if (r.canceled || r.selection === undefined) return;
  if (r.selection === L.length) { const l = L.find((q) => dist(v3(...q.spawn), p.location) < 40); return l ? stock(l) : p.sendMessage("§7Stand in a laboratory first."); } goTo(p, v3(...L[r.selection].spawn));
}
async function cities(p) {
  const l = local(p.location), [I, J] = cityOf(...tileAt(l.x, l.z)), o = [[0, 0], [I + 1, J], [I - 1, J], [I, J + 1], [I, J - 1], [I + 1, J + 1], [I - 1, J - 1]].filter(([a, b], i, all) => !(a === I && b === J) && all.findIndex(([c, d]) => c === a && d === b) === i), f = new ActionFormData().title("Travel").body("§7Every city joins the next by road, so you can also drive.");
  const WORD = { york: "Brick, steel and water towers", costa: "Pastel walls and palms", north: "Gables and timber by cold water", neon: "Tile towers and neon" }; for (const [a, b] of o) { const c = city(a, b); f.button(`§l${c.name}§r\n§8${WORD[c.style]}`); } const r = await f.show(p); if (!r.canceled) travel(p, ...o[r.selection]);
}
export async function supplies(p) {
  const o = [["perennial", 4], ["wildtype", 4], ["daylily", 4], ["labkit", 1]], N = { perennial: "Perennial Ampoule", wildtype: "Wildtype Jar", daylily: "Daylily Vial", labkit: "Laboratory Kit" }, f = new ActionFormData().title("Supplies").body("§7Use a sap on somebody who is out cold or strapped down, or on a zombie, wolf or skeleton."); for (const [k, n] of /** @type {[string, number][]} */ (o)) f.button(`${N[k]}${n > 1 ? ` x${n}` : ""}`, `textures/hh/ui/${k}`); const r = await f.show(p); if (r.canceled) return; const [k, n] = o[r.selection]; give(p, k, { amount: n }); sound(p.dimension, "sap.uncork", p.location);
}
async function subjects(p) {
  const all = living().filter((e) => e.dimension.id === p.dimension.id), f = new ActionFormData().title("Subjects").body(all.length ? "§7Choose one to bring to you" : "§7None yet"); for (const e of all) f.button(e.nameTag || e.typeId); if (!all.length) f.button("Close"); const r = await f.show(p), e = all[r.selection ?? -1]; if (r.canceled || !alive(e)) return;
  const d = p.getViewDirection(), l = p.location; e.teleport(v3(l.x + d.x * 2.5, l.y + 0.2, l.z + d.z * 2.5)); fx(p.dimension, "treat", mid(e, 1));
}
async function settings(p) {
  const s = prefs(p), K = Object.keys(QUALITY), f = new ModalFormData().title("Detail").dropdown("People, traffic, effects and building distance", K.map((k) => QUALITY[k].name), { defaultValueIndex: K.indexOf(s.quality) }).toggle("Camera shake", { defaultValue: s.shake }).toggle("Flashes", { defaultValue: s.flash }).toggle("Hints on screen", { defaultValue: s.hud }), r = await f.show(p); if (r.canceled) return;
  [s.quality, s.shake, s.flash, s.hud] = [K[Number(r.formValues[0])], r.formValues[1], r.formValues[2], r.formValues[3]]; savePrefs(p, s); ding(p, "ui.ready");
}
/** Building Permit: grows the city from where the player stands, in a world that has none. */
export async function permit(p) {
  if (anchor()) return void cities(p); const f = new ActionFormData().title("Building Permit").body("§7The city starts here and grows wherever you go. In this world it §flevels the ground§7: hills, trees and buildings in its way are replaced. Use a new world."); f.button("Build the city here"); f.button("Not now"); const r = await f.show(p); if (r.canceled || r.selection) return;
  const l = p.location; startCity({ x: Math.floor(l.x) - 286, y: Math.floor(l.y) - FEET, z: Math.floor(l.z) - 246, level: true }); title(p, "§6New York", "The first blocks are going up around you", 80); ding(p, "ui.title");
}

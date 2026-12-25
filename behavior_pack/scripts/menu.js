// The Casebook: settings, records and the effects bench. The lab bench block opens the order desk.
import { system, world } from "@minecraft/server";
import { ActionFormData, ModalFormData, MessageFormData } from "@minecraft/server-ui";
import { QUALITY, alive, attempt, ding, fx, give, later, mid, prefs, savePrefs, stats, title, v3, add, now, sound, dir, norm, dist, line } from "./lib.js";
import { POWERS } from "./powers/index.js";
import { MUTATIONS, SAPS, clearGrafts, inject, record } from "./saps.js";
import { living, log, sedate, SUBJECT } from "./subjects.js";
import { anchor, at, placeStreet, removePeople } from "./world.js";
import { incident, startIncident } from "./incident.js";
import { CITY } from "./data/city.js";

export const credits = (p, d = 0) => { const n = Math.max(0, Number(p.getDynamicProperty("hh:credits") ?? 3) + d); if (d) p.setDynamicProperty("hh:credits", n); return n; };
const icon = (n) => `textures/hh/ui/${n}`;
async function show(p, form) { const r = await attempt(() => form.show(p)); return r && !r.canceled ? r : null; }
const confirm = async (p, t, b, yes) => (await show(p, new MessageFormData().title(t).body(b).button1("Not now").button2(yes)))?.selection === 1;

export async function casebook(p) {
  ding(p, "ui.select"); const r = record(p), here = anchor(), f = new ActionFormData().title("Casebook"), go = [];
  const own = (r.powers ?? []).map((k) => POWERS[k].name).join(", ") || "none"; f.body(`Grafts: §6${own}§r\nMutation: ${r.mutation ? MUTATIONS[r.mutation].name : "none"}\nRequisitions: §6${credits(p)}§r\n${here ? "" : "§7Orchard Street is not built yet. Use the Building Permit."}`);
  const b = (t, i, fn) => { f.button(t, i && icon(i)); go.push(fn); };
  b("Settings", "casebook", () => settings(p)); if (here) b(incident() ? "Case in progress" : "Call a case", "permit", () => (incident() ? p.sendMessage(`§7${incident()}`) : startIncident(true))); b("Subjects", "wildtype", () => subjects(p)); if (here) b("Training yard", "piledriver", () => yard(p)); b("How the saps work", "perennial", () => help(p)); if (here) b("Go to", "express", () => travel(p));
  const s = await show(p, f); if (s) go[s.selection]?.();
}
async function settings(p) {
  const s = prefs(p), ks = Object.keys(QUALITY); const r = await show(p, new ModalFormData().title("Settings").dropdown("Visual quality", ["Low: fewer particles, short range", "Medium: balanced", "High: everything"], { defaultValueIndex: ks.indexOf(s.quality) }).toggle("Camera shake", { defaultValue: s.shake }).toggle("Bright flashes", { defaultValue: s.flash }).toggle("Power meter", { defaultValue: s.hud }));
  if (!r) return; const [q, shake, flash, hud] = r.formValues; savePrefs(p, { ...s, quality: ks[q], shake, flash, hud }); p.sendMessage(`§7Visuals: ${QUALITY[ks[q]].name}.`);
}
async function help(p) {
  await show(p, new ActionFormData().title("The three saps").body(["§6Perennial§r  One power, for good. Each power you do not have is equally likely. A body holds two; a third pushes out the oldest.", "§dWildtype§r  A power for good, plus a mutation. Four of the six help; two do not.", "§cDaylily§r  A power for four minutes. Doses within ten minutes of each other bring Wilt: weak and slow, longer each time.", "Hold a sap to use it on yourself. Aim it at a zombie, wolf or skeleton within five blocks to graft the animal instead.", "Powers: §7tap§r, §7hold§r and §7sneak§r each do something different. The hint shows when you first hold one."].join("\n\n")).button("Close"));
}
async function subjects(p) {
  const all = living(), f = new ActionFormData().title("Subjects").body(all.length ? `${all.length} of 12 tracked.` : "None alive. Graft an animal to begin."); for (const e of all) f.button(`${e.nameTag}\n${e.getProperty("hh:calm") ? "Sedated" : "Awake"}`); f.button("Past records"); f.button("Back"); const r = await show(p, f); if (!r) return;
  if (r.selection === all.length + 1) return casebook(p); if (r.selection === all.length) { await show(p, new ActionFormData().title("Records").body(log().map((l) => `${l.id} ${l.name}: ${SAPS[l.sap].name}, day ${l.day}, ${l.by}`).join("\n") || "Nothing yet.").button("Close")); return; }
  const e = all[r.selection]; if (!alive(e)) return; const calm = e.getProperty("hh:calm"), key = e.typeId.slice(11), s = await show(p, new ActionFormData().title(e.nameTag).body(SUBJECT[key][1]).button(calm ? "Wake it" : "Sedate it").button("Bring it here").button("Release it for good").button("Back")); if (!s || !alive(e)) return;
  if (s.selection === 0) sedate(e, !calm); else if (s.selection === 1) attempt(() => e.teleport(add(p.location, p.getViewDirection(), 2.5), { dimension: p.dimension })); else if (s.selection === 2) { fx(e.dimension, "daylily_wilt", mid(e, 0.8)); e.remove(); } else subjects(p);
}
const PLACES = [["Street, by the coffee cart", "n6"], ["Halcyon lobby", "desk"], ["The Glasshouse lab", "@lab"], ["Corner bodega", "deli"], ["Firehouse", "engine"], ["Subway mezzanine", "platform"], ["Training yard", "@yard"]];
async function travel(p) { const f = new ActionFormData().title("Go to"); for (const [n] of PLACES) f.button(n); const r = await show(p, f); if (!r) return; const k = PLACES[r.selection][1], to = k === "@lab" ? at(CITY.lab) : k === "@yard" ? at([68, CITY.ground + 1, 24]) : at(CITY.nodes[k]); attempt(() => p.teleport(to, { dimension: anchor().dim })); }

export async function orderDesk(p) {
  ding(p, "ui.select"); const c = credits(p), cost = { daylily: 1, wildtype: 1, perennial: 2 }, f = new ActionFormData().title("Glasshouse bench").body(`Requisitions: §6${c}§r\n§7Close a case on Orchard Street to earn two more.`); const ks = Object.keys(cost); for (const k of ks) f.button(`${SAPS[k].name}\n${cost[k]} requisition${cost[k] > 1 ? "s" : ""}`, icon(k)); f.button("Request a test animal\nFree"); f.button("Subjects"); const r = await show(p, f); if (!r) return;
  if (r.selection < ks.length) { const k = ks[r.selection]; if (c < cost[k]) { ding(p, "ui.deny"); return p.sendMessage("§cNot enough requisitions."); } credits(p, -cost[k]); give(p, k); ding(p, "ui.ready"); fx(p.dimension, "loot", mid(p, 1.4)); }
  else if (r.selection === ks.length) { const a = await show(p, new ActionFormData().title("Test animal").button("Zombie").button("Wolf").button("Skeleton")); if (!a) return; const id = ["zombie", "wolf", "skeleton"][a.selection], here = anchor(), to = here && dist(p.location, at(CITY.pen)) < 24 ? at(CITY.pen) : add(p.location, p.getViewDirection(), 3), e = attempt(() => p.dimension.spawnEntity("minecraft:" + id, to)); if (e) { for (const x of ["weakness", "slowness"]) e.addEffect(x, 12000, { amplifier: 4, showParticles: false }); e.addEffect("fire_resistance", 12000, { amplifier: 0, showParticles: false }); e.nameTag = "Test animal"; fx(p.dimension, "treat", mid(e, 1)); p.sendMessage("§7Delivered to the pen. Aim a sap at it from within five blocks."); } }
  else subjects(p);
}

// ---- training yard: try any power, or play one effect at a time and watch its cost --------------------------------
const PLAY = { "Kiln": ["kiln_gather", "kiln_scorch", "kiln_sparks", "kiln_vent", "kiln_smoke"], "Express": ["express_set", "express_rail", "express_wake", "express_hit", "express_brake", "express_lamp"], "Mooring": ["mooring_catch", "mooring_hold", "mooring_knot", "mooring_release", "mooring_splash", "mooring_spray"], "Circuit": ["circuit_node", "circuit_sparks", "circuit_flash", "circuit_creep", "circuit_ozone"], "Piledriver": ["pile_jab", "pile_hook", "pile_press", "pile_ring", "pile_crack", "pile_column", "pile_dust", "pile_chips"], "Saps": ["perennial_swirl", "perennial_burst", "perennial_halo", "wildtype_magenta", "wildtype_teal", "wildtype_burst", "daylily_swirl", "daylily_burst", "daylily_wilt"] };
const V = { dx: 0, dy: 0, dz: 1, len: 6, heat: 0.8, rad: 4, w: 1, spin: 180, hot: 0.7, size: 1, r: 1, g: 0.7, b: 0.3 };
async function yard(p) {
  const f = new ActionFormData().title("Training yard").body("Borrow a power, or watch effects one by one."); const ks = Object.keys(POWERS), gs = Object.keys(PLAY); for (const k of ks) f.button(`Borrow ${POWERS[k].name}`, icon(k)); for (const g of gs) f.button(`Watch: ${g}`); f.button("Return every graft"); const r = await show(p, f); if (!r) return;
  if (r.selection < ks.length) { give(p, ks[r.selection], { keep: true }); return p.sendMessage(`§7${POWERS[ks[r.selection]].hint}`); } const g = gs[r.selection - ks.length]; if (!g) { clearGrafts(p); return p.sendMessage("§7All grafts returned."); }
  attempt(() => p.teleport(at([80, CITY.ground + 1, 13.5]), { dimension: anchor().dim, facingLocation: at([80.5, CITY.ground + 2, 24.5]) })); PLAY[g].forEach((id, i) => later(20 + i * 36, () => { if (!alive(p)) return; const c = at([80.5, CITY.ground + 1.1, 24.5]); let used = 0; fx(p.dimension, id, id.startsWith("pile_") && !/jab|hook/.test(id) ? c : add(c, v3(0, 1.2, 0)), V); later(1, () => p.onScreenDisplay.setActionBar(`§6hh:${id}§r  §7${prefs(p).quality} quality, ${i + 1} of ${PLAY[g].length}`)); }));
}
export function initMenu() {
  world.afterEvents.itemUse.subscribe(({ source, itemStack }) => { if (itemStack.typeId === "hh:casebook") casebook(source); if (itemStack.typeId === "hh:permit") permit(source); });
}
async function permit(p) {
  if (p.dimension.id !== "minecraft:overworld") return p.sendMessage("§cOrchard Street only fits in the Overworld."); const had = anchor(); if (!(await confirm(p, "Building Permit", `This puts Orchard Street here: 96 blocks long, 48 wide and 40 tall, with the street at your feet.\n\n§cIt replaces everything in that space.§r${had ? "\n\nThe old street stays where it is, but its people move here." : ""}`, "Build it here"))) return; placeStreet(p);
}

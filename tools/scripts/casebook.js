// The Casebook: your file, your powers, contracts, the heroes, the laboratory, travel and settings. Everything a button opens exists.
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { QUALITY, alive, attempt, ding, dist, fx, give, has, later, mid, now, overworld, prefs, savePrefs, sound, title, v3 } from "./lib.js";
import { anchor, at, cityName, goTo, labs, startCity, stock, travel, unrollLab } from "./world.js";
import { FEET, G, city, cityOf, tileAt } from "./plan.js";
import { local } from "./world.js";
import { living, log } from "./subjects.js";
import { POWERS, RARITY, hint, st } from "./powers/index.js";
import { FLASH, MUTATIONS, SAPS, SLOTS, hold, odds, record } from "./saps.js";
import { fameName, file, level, money, rankName } from "./fame.js";
import { CAST, stats } from "./heroes.js";
import { JOBS, drop, job, take } from "./jobs.js";
import { yard } from "./yard.js";
import { arrivals } from "./cinema.js";
import { event } from "./events.js";
import { hour } from "./talk.js";

const icon = (n) => `textures/hh/ui/${n}`, show = async (p, f) => { const r = await attempt(() => f.show(p)); return r && !r.canceled ? r : null; };
const bar = (v, n = 10) => "§a" + "|".repeat(Math.round((v / 100) * n * 2)) + "§8" + "|".repeat(n * 2 - Math.round((v / 100) * n * 2)) + "§r";
export async function casebook(p) {
  ding(p, "ui.select"); const L = labs(), here = anchor() ? cityName(p) : undefined, r = record(p), f = file(p), own = r.powers ?? [], b = st(p).brief, j = job(p), ev = event(), go = [];
  const m = new ActionFormData().title("Casebook").body(`${here ? `§7${here.name}, ${hour().name}` : "§7No city in this world yet"}\n${fameName(f.fame)}§r §8(${f.fame > 0 ? "+" : ""}${Math.round(f.fame)})§r   §3${rankName(f.stand)}§r\n§7Powers §f${own.length} of ${SLOTS}§7${b ? ` and ${POWERS[b.id].name} for now` : ""}   Dose credit §f${f.money}${f.heat > 0 ? `\n§cWanted: ${Math.ceil(f.heat)} of 5` : ""}${ev && !ev.over ? `\n§e${ev.name}` : ""}`);
  const add = (t, i, fn) => { m.button(t, icon(i)); go.push(fn); };
  add("§lPowers§r\n§8What you have and what it does", "nova", () => powers(p)); add("§lCompound X§r\n§8Doses, odds and side effects", "perennial", () => supplies(p)); if (here) add(j ? "§lDrop the contract§r" : "§lContracts§r\n§8Short jobs, paid in doses", "mission", () => (j ? drop(p, "Contract dropped.") : contracts(p)));
  add("§lMy laboratory§r\n§8Go there now", "labkit", () => toLab(p, L)); add("§lSubjects§r\n§8Call them to you", "wildtype", () => subjects(p)); add("§lHeroes§r\n§8Who is out there", "camera", () => heroes(p)); if (here) add("§lTravel§r\n§8Other cities", "permit", () => cities(p)); add("§lTraining yard§r\n§8Try everything", "target", () => yard(p)); add("§lSettings§r\n§8Detail, shake, flashes", "gear", () => settings(p)); add("§lHow to play§r", "casebook", () => help(p));
  const q = await show(p, m); if (q) go[q.selection]?.();
}
async function powers(p) {
  const r = record(p), own = r.powers ?? [], b = st(p).brief, all = b && !own.includes(b.id) ? [...own, b.id] : own, m = MUTATIONS[r.mutation], f = new ActionFormData().title("Powers").body(`${all.length ? "§7Tap one to put it back in your bag." : "§7None yet. Take Compound X from your bag: use it while looking at nobody."}${m ? `\n\nMutation: ${m.good ? "§a" : "§c"}${m.name}§7, ${m.text}.` : ""}`);
  for (const k of all) f.button(`§l${POWERS[k].name}§r §8${RARITY[POWERS[k].rarity].name}\nLevel ${level(p, k)}${b?.id === k ? `, ${Math.ceil((b.until - now()) / 1200)} min left` : ""}`, icon(k)); f.button("Bare Hands\n§8Fight without a power", icon("fists")); f.button("Back"); const q = await show(p, f); if (!q) return; if (q.selection > all.length) return void casebook(p); if (q.selection === all.length) { if (!has(p, "fists")) give(p, "fists", { keep: true }); return; } const k = all[q.selection]; hold(p, k); p.sendMessage(`§6${POWERS[k].name}§r  §7${hint(POWERS[k])}`);
}
/** Credit buys doses. Creative players and people with no credit left still get the free Flash of the day. */
export async function supplies(p) {
  const f = file(p), o = odds(p), cost = { perennial: 2, wildtype: 1, daylily: 1 }, free = attempt(() => p.getGameMode() === "Creative", false), day = Math.floor(attempt(() => overworld() && p.dimension && dayNow(), 0)), gift = f.gift !== day;
  const T = Object.entries(o).map(([k, v]) => `${RARITY[k].col}${RARITY[k].name}§7 ${v.share.toFixed(0)}%`).join("   "), m = new ActionFormData().title("Compound X").body(`§6Compound X§7 gives a power for good. §dWild§7 does too, with a mutation: half are good, half are not. §cFlash§7 lasts four minutes, and doses close together hurt.\n\nYour odds now:\n${T}\n§8Every power in a tier is equally likely. You never get one you already have.\n\n§7Dose credit: §f${f.money}`);
  const S = Object.keys(cost); for (const k of S) m.button(`${SAPS[k].name}\n§8${free ? "free" : `${cost[k]} credit`}`, icon(k)); m.button(gift ? "Free Flash of the day" : "Free Flash: come back tomorrow", icon("daylily")); m.button("Laboratory Kit\n§8free", icon("labkit")); m.button("Back"); const q = await show(p, m); if (!q) return;
  if (q.selection === 5) return casebook(p); if (q.selection === 4) { if (!has(p, "labkit")) give(p, "labkit"); return; } if (q.selection === 3) { if (!gift) return ding(p, "ui.deny"); f.gift = day; money(p, 0); return got(p, "daylily"); } const k = S[q.selection]; if (!free && !money(p, -cost[k])) { ding(p, "ui.deny"); return p.sendMessage("§cNot enough credit. §7Contracts and closed cases pay in doses."); } got(p, k);
}
import { world } from "@minecraft/server"; const dayNow = () => world.getDay();
const got = (p, k) => { give(p, k); sound(p.dimension, "sap.uncork", p.location); fx(p.dimension, "loot", mid(p, 1.4)); };
async function contracts(p) { const ks = Object.keys(JOBS), f = file(p), m = new ActionFormData().title("Contracts").body(`§7Standing with Halcyon: §f${rankName(f.stand)}\n${bar(f.stand)}\n§7Contracts kept: §f${f.jobs}§7   Cases closed: §f${f.saves}`); for (const k of ks) { const J = JOBS[k]; m.button(`§l${J.name}§r${J.need && f.stand < J.need ? " §8locked" : ""}\n§8${J.pay[0] ? `${J.pay[0]} credit` : "double case pay"}`, icon(J.icon)); } const q = await show(p, m); if (!q) return; const k = ks[q.selection], J = JOBS[k], c = await show(p, new ActionFormData().title(J.name).body(`§7${J.text}`).button("Take it", icon("mission")).button("Not now")); if (!c || c.selection) return; const no = take(p, k); if (no) { ding(p, "ui.deny"); p.sendMessage(`§e${no}`); } }
async function heroes(p) { const f = new ActionFormData().title("Heroes").body(Object.keys(CAST).map((k) => { const c = CAST[k], s = stats(k); return `§6${c.name}§r §7${c.real}, ${c.job}\n§8${c.power}. ${c.note}§r\n§7Public   ${bar(s.pop)}\n§7Halcyon ${bar(s.app)}\n§7Conscience ${bar(s.mor)}`; }).join("\n\n")); if (anchor()) f.button("Watch the arrival film", icon("camera")); f.button("Back"); const q = await show(p, f); if (!q) return; if (anchor() && q.selection === 0) { if (!(await arrivals(p))) p.sendMessage("§7Stand on a street in a built part of the city, with nothing going on."); } else casebook(p); }
async function help(p) { await show(p, new ActionFormData().title("How to play").body(["§6Powers§r  Hold the power in your hand. §eTap§r, §ehold§r and §esneak and tap§r are three different moves. The bar at the bottom shows energy; the two diamonds are the tap and the sneak move getting ready.", "§6Compound X§r  Look at nobody and use it to inject yourself. Aim at somebody who is out cold, strapped down, or at a zombie, wolf or skeleton, to use it on them.", "§6The laboratory§r  Knock somebody out: three hits, or one from behind. Tap to grab, walk to drag, tap a table to strap them in.", "§6The street§r  Tap people to talk. Hurting them in view makes you wanted; at three stars a hero comes for you. Lie low and it fades.", "§6Cases§r  Robberies, fires and runaway grafts happen by themselves. Help, and the street and Halcyon pay. A runner on their knees is your decision.", "§6Bare Hands§r  Tap for a combo, hold to block, sneak to dodge or throw. A block raised just before the blow turns it round."].join("\n\n")).button("Close")); }
async function toLab(p, L) {
  if (!L.length) { p.sendMessage("§7You have no laboratory yet. Use the Laboratory Kit where you want one."); if (!has(p, "labkit")) give(p, "labkit"); return; }
  const f = new ActionFormData().title("My laboratory"); for (const l of L) f.button(l.name); f.button("Restock the cells here"); const r = await show(p, f); if (!r) return;
  if (r.selection === L.length) { const l = L.find((q) => dist(v3(...q.spawn), p.location) < 40); return l ? stock(l) : p.sendMessage("§7Stand in a laboratory first."); } goTo(p, v3(...L[r.selection].spawn));
}
async function cities(p) {
  const l = local(p.location), [I, J] = cityOf(...tileAt(l.x, l.z)), o = [[0, 0], [I + 1, J], [I - 1, J], [I, J + 1], [I, J - 1], [I + 1, J + 1], [I - 1, J - 1]].filter(([a, b], i, all) => !(a === I && b === J) && all.findIndex(([c, d]) => c === a && d === b) === i), f = new ActionFormData().title("Travel").body("§7Every city joins the next by road, so you can also drive, run or fly.");
  const WORD = { york: "Brick, steel and water towers", costa: "Pastel walls and palms", north: "Gables and timber by cold water", neon: "Tile towers and neon" }; for (const [a, b] of o) { const c = city(a, b); f.button(`§l${c.name}§r\n§8${WORD[c.style]}`); } const r = await show(p, f); if (r) travel(p, ...o[r.selection]);
}
async function subjects(p) {
  const all = living().filter((e) => e.dimension.id === p.dimension.id), past = log(), f = new ActionFormData().title("Subjects").body(all.length ? "§7Choose one to bring to you" : "§7Nobody at the moment"); for (const e of all) f.button(e.nameTag || e.typeId); f.button("Past records"); const r = await show(p, f); if (!r) return;
  if (r.selection === all.length) return void show(p, new ActionFormData().title("Records").body(past.map((l) => `§6${l.id}§r ${l.name}${l.was ? `, once ${l.was}` : ""}\n§8${SAPS[l.sap]?.name ?? l.sap}, day ${l.day}`).join("\n") || "§7Nothing yet.").button("Close")); const e = all[r.selection]; if (!alive(e)) return;
  const d = p.getViewDirection(), l = p.location; e.teleport(v3(l.x + d.x * 2.5, l.y + 0.2, l.z + d.z * 2.5)); fx(p.dimension, "treat", mid(e, 1));
}
async function settings(p) {
  const s = prefs(p), K = Object.keys(QUALITY), r = await show(p, new ModalFormData().title("Settings").dropdown("Detail: particles, people, traffic and building distance", K.map((k) => QUALITY[k].name), { defaultValueIndex: K.indexOf(s.quality) }).toggle("Camera shake", { defaultValue: s.shake }).toggle("Bright flashes", { defaultValue: s.flash }).toggle("Bars and hints on screen", { defaultValue: s.hud }).toggle("Robberies and fires start by themselves", { defaultValue: s.events !== false })); if (!r) return;
  [s.quality, s.shake, s.flash, s.hud, s.events] = [K[Number(r.formValues[0])], r.formValues[1], r.formValues[2], r.formValues[3], r.formValues[4]]; savePrefs(p, s); ding(p, "ui.ready");
}
/** Building Permit: grows the city from where the player stands, in a world that has none. */
export async function permit(p) {
  if (anchor()) return void cities(p); const r = await show(p, new ActionFormData().title("Building Permit").body("§7The city starts here and grows wherever you go. In this world it §flevels the ground§7: hills, trees and buildings in its way are replaced. Use a new world.").button("Build the city here").button("Not now")); if (!r || r.selection) return;
  const l = p.location; startCity({ x: Math.floor(l.x) - 286, y: Math.floor(l.y) - FEET, z: Math.floor(l.z) - 246, level: true }); title(p, "§6New York", "The first blocks are going up around you", 80); ding(p, "ui.title");
}

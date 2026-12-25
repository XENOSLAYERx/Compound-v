// HOTHOUSE. Everything the add-on runs starts here.
import { system, world } from "@minecraft/server";
import { add, aim, attempt, fx, give, has, later, onHit, overworld, prefs, title, v3 } from "./lib.js";
import { anchor, busy, initWorld, labs, request, startCity, unrollLab, work } from "./world.js";
import { initSignals } from "./signals.js";
import { folk, initPeople } from "./people.js";
import { count, initTraffic } from "./traffic.js";
import { SAPS, initSubjects } from "./subjects.js";
import { initCaptive, onSupplies, station, useSap } from "./captive.js";
import { casebook, permit, supplies } from "./casebook.js";

system.beforeEvents.startup.subscribe(({ blockComponentRegistry: r }) => {
  r.registerCustomComponent("hh:station", { onPlayerInteract: ({ block, player }) => { if (player) attempt(() => station(player, block)); } });
});
world.afterEvents.worldLoad.subscribe(() => {
  initWorld(); initSignals(); initPeople(); initTraffic(); initSubjects(); initCaptive(); onSupplies(supplies);
  console.warn("HOTHOUSE ready");
});
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => {
  if (p.typeId !== "minecraft:player" || !i.typeId.startsWith("hh:")) return; const k = i.typeId.slice(3);
  if (k === "casebook") casebook(p); else if (k === "permit") permit(p); else if (k === "labkit") { if (p.getGameMode() !== "Creative") p.getComponent("minecraft:inventory").container.setItem(p.selectedSlotIndex, undefined); unrollLab(p); }
  else if (k in SAPS) { const e = aim(p, 5, 0.9); if (e) useSap(p, k, e); else p.onScreenDisplay.setActionBar("§eAim at somebody who is out cold or strapped down, or at an animal. §7Injecting yourself is not part of this build."); }
});
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
  if (!initialSpawn) return; prefs(p); if (p.getDynamicProperty("hh:met")) return; p.setDynamicProperty("hh:met", true);
  later(30, () => { give(p, "casebook", { keep: true }); give(p, "perennial", { amount: 2 }); give(p, "wildtype", { amount: 2 }); give(p, "daylily", { amount: 2 }); const L = labs(); if (!L.length) { give(p, "labkit"); give(p, "permit"); title(p, "§6HOTHOUSE", "Laboratory Kit: your lab. Building Permit: the city.", 100); } else title(p, "§6Your laboratory", "Three specimens in the cells. The city is outside.", 100); });
});
/** Used once to make the ready-made world: starts the flat-water city at a fixed place. */
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceType }) => { if (id !== "hh:found" || sourceType !== "Server" || anchor()) return; startCity(JSON.parse(message)); let n = 0; const t = [];
  for (let i = -1; i <= 3; i++) for (let j = -1; j <= 4; j++) t.push([i, j]); t.sort((a, b) => Math.hypot(a[0] - 2, a[1] - 3) - Math.hypot(b[0] - 2, b[1] - 3)); for (const [i, j] of t) request(i, j, () => { if (++n === t.length) later(40, () => console.warn("HH FOUNDED " + JSON.stringify(work))); }); });
/** For tests and for `/scriptevent hh:stats`. */
system.afterEvents.scriptEventReceive.subscribe(({ id }) => { if (id === "hh:stats") console.warn("HH " + JSON.stringify({ ...work, ...count(), people: folk.size, busy: busy() })); });

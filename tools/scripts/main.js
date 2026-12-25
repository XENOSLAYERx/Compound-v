// HOTHOUSE. Everything the add-on runs starts here.
import { system, world } from "@minecraft/server";
import { add, aim, flat, attempt, fx, give, has, later, onHit, overworld, prefs, title, v3 } from "./lib.js";
import { anchor, busy, initWorld, labs, request, startCity, unrollLab, work } from "./world.js";
import { initSignals } from "./signals.js";
import { folk, initPeople, jobOf, onCrime, reactTo } from "./people.js";
import { count, initTraffic, onTheft } from "./traffic.js";
import { canGraft, initSubjects } from "./subjects.js";
import { initCaptive, onSupplies, station, useSap } from "./captive.js";
import { SAPS, initSaps, selfInject } from "./saps.js";
import { initPowers, onPower, st } from "./powers/index.js";
import { fame, file, heat, initFame } from "./fame.js";
import { initHeroes } from "./heroes.js";
import { event, initEvents } from "./events.js";
import { initJobs } from "./jobs.js";
import { initCinema } from "./cinema.js";
import { initYard } from "./yard.js";
import { initTalk } from "./talk.js";
import { casebook, permit, supplies } from "./casebook.js";

system.beforeEvents.startup.subscribe(({ blockComponentRegistry: r }) => {
  r.registerCustomComponent("hh:station", { onPlayerInteract: ({ block, player }) => { if (player) attempt(() => station(player, block)); } });
});
world.afterEvents.worldLoad.subscribe(() => {
  for (const start of [initWorld, initTalk, initSignals, initPeople, initTraffic, initSubjects, initCaptive, initPowers, initFame, initSaps, initHeroes, initEvents, initJobs, initCinema, initYard]) try { start(); } catch (e) { console.warn(`HOTHOUSE ${start.name}: ${e}`); }
  onSupplies(supplies);
  // what the street sees is what the law knows
  const last = new Map(); onCrime((p, saw) => { const t = system.currentTick, ev = event(); if (ev && !ev.over && flat(p.location, ev.at) < 28) return; /* nobody reports the person putting the fire out */ if (t - (last.get(p.id) ?? -999) < 80) return; last.set(p.id, t); heat(p, saw > 3 ? 1 : 0.6, "seen by witnesses"); fame(p, -2); });
  onTheft((p, car, moving) => { heat(p, moving ? 1 : 0.5, moving ? "carjacking" : "stolen car"); fame(p, moving ? -3 : -1); }); onPower((p, id) => reactTo(p, id));
  console.warn("HOTHOUSE ready");
});
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => {
  if (p.typeId !== "minecraft:player" || !i.typeId.startsWith("hh:")) return; const k = i.typeId.slice(3); if (st(p).scene) return;
  if (k === "casebook") casebook(p); else if (k === "permit") permit(p); else if (k === "labkit") { if (p.getGameMode() !== "Creative") p.getComponent("minecraft:inventory").container.setItem(p.selectedSlotIndex, undefined); unrollLab(p); }
  else if (k in SAPS) { const e = aim(p, 5, 0.9); if (e && canGraft(e)) useSap(p, k, e); else if (!event() || !e || e.typeId !== "hh:runner") selfInject(p, k); }
});
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
  if (!initialSpawn) return; prefs(p); if (p.getDynamicProperty("hh:met")) return; p.setDynamicProperty("hh:met", true);
  later(30, () => { give(p, "casebook", { keep: true }); give(p, "perennial", { amount: 2 }); give(p, "wildtype", { amount: 1 }); give(p, "daylily", { amount: 2 }); give(p, "fists", { keep: true }); const L = labs(); if (!L.length) { give(p, "labkit"); give(p, "permit"); title(p, "§6HOTHOUSE", "Laboratory Kit: your lab. Building Permit: the city.", 100); } else title(p, "§6Your laboratory", "Take Compound X, or try it on someone. The city is outside.", 100); });
});
/** Used once to make the ready-made world: starts the flat-water city at a fixed place. */
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceType }) => { if (id !== "hh:found" || sourceType !== "Server" || anchor()) return; startCity(JSON.parse(message)); let n = 0; const t = [];
  for (let i = -1; i <= 3; i++) for (let j = -1; j <= 4; j++) t.push([i, j]); t.sort((a, b) => Math.hypot(a[0] - 2, a[1] - 3) - Math.hypot(b[0] - 2, b[1] - 3)); for (const [i, j] of t) request(i, j, () => { if (++n === t.length) later(40, () => console.warn("HH FOUNDED " + JSON.stringify(work))); }); });
/** For tests and for `/scriptevent hh:stats`. */
system.afterEvents.scriptEventReceive.subscribe(({ id }) => { if (id === "hh:stats") console.warn("HH " + JSON.stringify({ ...work, ...count(), people: folk.size, busy: busy() })); });

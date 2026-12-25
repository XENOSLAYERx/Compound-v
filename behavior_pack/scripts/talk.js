// Who the citizens are: names, tempers, where they are going at this hour, and what they say about what is happening to them.
import { system, world } from "@minecraft/server";
import { alive, attempt, dist, fx, later, mid, now, overworld, pick, sound } from "./lib.js";

const FIRST = "Rosa Dev Marguerite Tomas Ngozi Pearl Iskander Lucille Kwame Bea Anselm Priya Otis Yara Clement Mei Dolores Farid Hattie Joaquin Sunny Wendell Amina Gus Noor Ilse Ramon Tilda Ezra Coral Mateus Fern Obadiah Lan Vera Desmond Zofia Cyrus Nell Hugo".split(" ");
const LAST = "Delgado Okafor Brennan Castellan Whitlock Ferreira Adler Mbeki Quintero Lindqvist Rao Tamburro Vance Kowalski Achterberg Song Halloran Bashir Pruitt Mercado Oyelaran Novak Teague Duarte Eastman Mistry Cho Marchetti Fontaine Abara".split(" ");
/** Six tempers. `nerve` is how likely they are to stay and watch; `like` shifts how they take a hero. */
export const TEMPER = [
  { id: "warm", nerve: 0.4, like: 1 }, { id: "sour", nerve: 0.5, like: -1 }, { id: "nervous", nerve: 0.05, like: 0 }, { id: "starstruck", nerve: 0.8, like: 2 }, { id: "sharp", nerve: 0.5, like: -1 }, { id: "brave", nerve: 0.95, like: 1 },
];
const seed = (id) => { let h = 2166136261; for (const c of String(id)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
export function who(e) { const h = seed(e.id); return { name: attempt(() => String(e.getDynamicProperty("hh:name") ?? "")) || `${FIRST[h % FIRST.length]} ${LAST[(h >>> 8) % LAST.length]}`, temper: TEMPER[(h >>> 16) % 6], cover: ["Bronze", "Bronze", "Bronze", "Brass", "Brass", "Verdigris"][(h >>> 20) % 6] }; }
export function christen(e) { const w = who(e); attempt(() => { if (!e.getDynamicProperty("hh:name")) e.setDynamicProperty("hh:name", w.name); if (!e.nameTag) e.nameTag = w.name; }); return w; }

/** Parts of the day. `out` scales how many people walk about; `mix` weights the eight jobs (paramedic, fire, police, reporter, cook, courier, builder, clerk). */
export const HOURS = [
  { from: 23000, name: "dawn", out: 0.6, mix: [1, 1, 1, 1, 3, 3, 3, 2], to: "work" }, { from: 1000, name: "morning", out: 1, mix: [1, 1, 1, 1, 1, 3, 3, 5], to: "work" }, { from: 5500, name: "lunch", out: 1.25, mix: [1, 1, 1, 1, 3, 2, 3, 5], to: "lunch" },
  { from: 7500, name: "afternoon", out: 1, mix: [1, 1, 1, 2, 1, 4, 3, 3], to: "errand" }, { from: 11000, name: "evening", out: 1.15, mix: [1, 1, 1, 2, 3, 1, 1, 4], to: "home" }, { from: 13500, name: "night", out: 0.5, mix: [2, 1, 4, 2, 2, 1, 0, 1], to: "home" },
];
export function hour() { const t = world.getTimeOfDay(); let h = HOURS[0]; for (const q of [...HOURS].sort((a, b) => a.from - b.from)) if (t >= q.from) h = q; return t < 1000 ? HOURS[0] : h; }
export function jobNow() { const m = hour().mix; let n = Math.random() * m.reduce((a, b) => a + b); for (let i = 0; i < 8; i++) if ((n -= m[i]) < 0) return i; return 7; }

const L = {
  hello: { warm: ["Morning. Mind the puddle.", "You look like you know where you're going. Lucky.", "Best bagels on this street, two doors down."], sour: ["What.", "If it's a survey, no.", "Rent's up. Again."], nervous: ["Oh. Hi. Sorry. Hi.", "Is it safe here? It feels safe. Is it?", "I take the long way now. Less glass."], starstruck: ["I saw Tungsten land on that roof. That one!", "I have eleven of Halyard's autographs. Two are real.", "Do you think they ever get cold up there?"], sharp: ["Read your policy. Page nine. Then we'll talk.", "Halcyon owns the clinic, the ambulance and the hero. Convenient.", "Nobody saves you for free in this town."], brave: ["I pulled a guy out of the river once. No cape.", "If something kicks off, stand behind me.", "Need a hand with something?"] },
  job: [["Two calls last night. Both slipped on confetti.", "Sit down if you feel faint. Don't be a hero."], ["Hydrant on the corner sticks. We've reported it nine times.", "Smoke first, flames second. Remember that."], ["Keep it moving.", "Anything flying over the speed limit is my problem too."], ["Off the record, who's paying you?", "I've got a headline. I need a disaster to go with it."], ["Coffee's fresh. Well. It was.", "Sit anywhere. Not there."], ["Twelve floors, no lift, one envelope.", "Signature here. And here. And there."], ["They want it up by spring. Somebody keeps throwing cars at it.", "Hard hat past the tape."], ["Your claim is important to us.", "Bronze cover? We'll do our best."]],
  hours: { dawn: ["Too early.", "The city's almost pretty at this hour."], morning: ["I'm late. I'm always late.", "Clocking in. Pray for me."], lunch: ["Half an hour. Forty minutes if nobody looks.", "Noodles or a slice?"], afternoon: ["Three more hours.", "One more errand, then home."], evening: ["Finally going home.", "Shoes off, radio on. That's the plan."], night: ["Shouldn't be out this late.", "Night buses are for the brave."] },
  love: ["It's you! Can I get a picture?", "My kid has your picture on the fridge.", "You're the reason I still walk home."], fear: ["Please. I don't want trouble.", "Take the wallet. There's a library card, keep it.", "I didn't see anything. I never see anything."],
  wanted: ["You're on the news. The bad part.", "Police were asking about you."], crime: ["Did you see that? They just ran out with it!", "Somebody call somebody!"], fire: ["Everything I own is in there.", "Is everyone out? Is everyone out?"], after: ["That was something. Were you there? I was there.", "They'll have it swept up by five."], rain: ["Of course it's raining. I washed the car.", "Lovely weather for lichen."],
  halyard: ["Halyard carried my mother down six flights. Never sent a bill.", "You can hear Halyard laughing from the next block."], tungsten: ["Tungsten asked for my policy number before my name.", "Good hair, though. Tungsten. Credit where it's due."], captive: ["Where am I? What is this place?", "People will come looking for me.", "I have a cat. Somebody has to feed the cat."],
};
/** What this person would say to this player right now. `news` comes from the event desk, `fame` and `heat` from the player's file. */
export function line(e, job, { fame = 0, heat = 0, news = "", state = "walk" } = {}) {
  const w = who(e), o = []; if (state === "captive") return pick(L.captive); if (fame <= -25) return pick(L.fear);
  if (news === "robbery" || news === "loose") o.push(...L.crime, ...L.crime); if (news === "fire") o.push(...L.fire, ...L.fire); if (news === "after") o.push(...L.after); if (heat >= 2) o.push(...L.wanted, ...L.wanted); if (fame >= 25) o.push(...L.love, ...(w.temper.like > 0 ? L.love : []));
  if (raining) o.push(...L.rain); o.push(...L.hello[w.temper.id], ...L.hello[w.temper.id], ...L.job[job], ...L.hours[hour().name], ...(Math.random() < 0.35 ? L[pick(["halyard", "tungsten"])] : [])); return pick(o);
}
let raining = false;
/** The API reports weather only when it changes, so this remembers the last report. */
export const initTalk = () => world.afterEvents.weatherChange.subscribe((ev) => { if (ev.dimension === "minecraft:overworld") raining = ev.newWeather !== "Clear"; });
const said = new Map();
/** Speech floats over the head for a moment, where the name usually is. */
export function say(e, text, ticks = 70) {
  if (!alive(e)) return; const base = said.get(e.id)?.base ?? e.nameTag, k = {}; said.set(e.id, { base, k }); e.nameTag = `§7${base}§r\n§f${wrap(text)}`; fx(e.dimension, "talk", mid(e, 2.35)); later(ticks, () => { const s = said.get(e.id); if (s?.k !== k) return; said.delete(e.id); if (alive(e)) e.nameTag = s.base; });
}
const wrap = (t) => { const o = [""]; for (const w of t.split(" ")) { if ((o[o.length - 1] + w).length > 26) o.push(""); o[o.length - 1] += (o[o.length - 1] ? " " : "") + w; } return o.join("\n"); };

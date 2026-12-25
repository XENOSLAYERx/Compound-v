// Where everything is in the endless city. Pure arithmetic: no game imports, so tools/preview and the tests can run it too.
// A tile is one avenue (west), one street (north) and one block. The same tile always gets the same buildings.
import { CITY } from "./data/city.js";

export const G = CITY.ground, FEET = G + 1;
export const TW = CITY.tile[0], TD = CITY.tile[1];
const CW = 8, CD = 10, OI = 2, OJ = 3;                       // a city is 7 x 9 blocks with a river on its east and south side
const mod = (a, n) => ((a % n) + n) % n;
export function hash(i, j, k = 0) { let h = (i * 374761393 + j * 668265263 + k * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); h = Math.imul(h ^ (h >>> 16), 2246822519); return ((h ^ (h >>> 14)) >>> 0) / 4294967296; }

export const STYLES = ["york", "costa", "north", "neon"];
const NAMES = {
  york: ["New York", "Port Ellery", "Garrison", "Harrow Falls", "Union Reach"], costa: ["Costa Clara", "Marisol", "Bahia Verde", "Palmetto Key", "Solana"],
  north: ["Nordhavn", "Eiderstad", "Vinterholm", "Skagen Quay", "Fjellby"], neon: ["Shin-Akari", "Hoshi Bay", "Kiyotaka", "Lumen Ward", "Sakurazaka"],
};
export const cityOf = (i, j) => [Math.floor((i + OI) / CW), Math.floor((j + OJ) / CD)];
/** Neighbouring cities never share a style. The home city is New York. */
export function city(I, J) { const style = STYLES[mod(I + 2 * J, 4)], n = NAMES[style]; return { I, J, style, name: I || J ? n[1 + Math.floor(hash(I, J, 9) * (n.length - 1))] : n[0], tile: [I * CW - OI + 3, J * CD - OJ + 4] }; }
export const tileAt = (x, z) => [Math.floor(x / TW), Math.floor(z / TD)];
export const isCore = (i, j) => i >= 0 && i < 3 && j >= 0 && j < 4;
export const eastbound = (j) => mod(j, 2) === 0;

const LOTS = { nw: [0, 0], sw: [0, 40], ne: [74, 0], se: [74, 40], w: [0, 20], e: [74, 20] };
const COMMON = ["school", "parking", "depot", "market", "hospital"];
/** [structure, x, y, z] parts in tile coordinates, with shopkeepers and parking places. */
export function plan(i, j) {
  if (isCore(i, j)) return { kind: "core", style: "york", parts: CITY.core.tiles[`${i},${j}`], keep: [], spots: [] };
  const [I, J] = cityOf(i, j), style = city(I, J).style, par = mod(j, 2), rx = mod(i + OI, CW) === CW - 1, rz = mod(j + OJ, CD) === CD - 1;
  if (rx || rz) return { kind: "river", style, parts: CITY.river[(rx && rz ? "c" : rx ? "x" : "z") + par], keep: [], spots: [] };
  const S = CITY.styles[style], parts = [...S.ground[par][hash(i, j, 1) < 0.5 ? 0 : 1]], keep = [], spots = [], r = hash(i, j, 2);
  const put = (list, dx, dz) => { for (const [n, x, y, z] of list) parts.push([n, x + dx, y, z + dz]); };
  if (r < 0.24) { put(S.marks[Math.floor((r / 0.24) * S.marks.length)], 24, 16); return { kind: "landmark", style, parts, keep, spots }; }
  if (r < 0.36) { const c = CITY.common[COMMON[Math.floor(((r - 0.24) / 0.12) * COMMON.length)]]; put(c.parts, 24, 16); for (const [t, x, y, z, d] of c.spots) spots.push([t, x + 24, y, z + 16, d]); return { kind: "common", style, parts, keep, spots }; }
  let k = 10;
  const lot = (slot, x, z) => { const o = S.lots[slot], q = o[Math.floor(hash(i, j, k++) * o.length)]; put(q.parts, 24 + x, 16 + z); for (const [job, a, b, c, d] of q.keep) keep.push([job, a + 24 + x, b, c + 16 + z, d]); };
  for (const s in LOTS) lot(s, ...LOTS[s]);
  for (const [s, z] of [["n", 0], ["s", 36]]) { const wide = Math.floor(hash(i, j, k++) * 4); for (let u = 0; u < 4; u++) { if (u === wide && wide < 3) { lot(s + "2", 22 + 13 * u, z); u++; } else lot(s, 22 + 13 * u, z); } }
  return { kind: "rows", style, parts, keep, spots };
}

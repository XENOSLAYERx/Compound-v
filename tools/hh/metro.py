"""An endless city. The hand-made core (city.py) sits at the origin; everything around it is put together by the game from
this library as somebody travels: one road tile, then corner and row buildings on fixed lots, or one landmark over the whole block.
A tile is 120 x 76: its west avenue (24), its north street (16) and a 96 x 60 block. Four city styles, each with its own walls,
roofs, trees and signs. Pieces are cut into tight boxes so empty air is neither stored nor placed."""
import hashlib
from . import city as C
from .city import *
from .city import G, F, H, building, glass_tower, deco_tower, tree, fountain, slab, log, save
TW, TD = 120, 76
STYLE = {
    "york": dict(tree="oak", res=RESI, neon=False, fe=True, tank=None, tower=[("glass", "blue"), ("deco", "tan"), ("glass", "bronze"), ("deco", "lime"), ("glass", "green"), ("deco", "slate")]),
    "costa": dict(tree="palm", res=[("coral", "plain", "w"), ("mint", "plain", "w"), ("butter", "cream", "w"), ("sky", "plain", "w"), ("chalk", "plain", "k"), ("coral", "cream", "w"), ("butter", "plain", "k")], neon=False, fe=False, tank=False, tower=[("glass", "green"), ("flat", "chalk"), ("glass", "blue"), ("flat", "coral")]),
    "north": dict(tree="spruce", res=[("timber", "gable", "k"), ("ochre", "gable", "w"), ("rust", "gable", "w"), ("fjord", "gable", "w"), ("timber", "gable", "w"), ("chalk", "gable", "k"), ("red", "gable", "w")], neon=False, fe=False, tank=False, tower=[("deco", "brownstone"), ("glass", "bronze"), ("deco", "soot"), ("flat", "fjord")]),
    "neon": dict(tree="cherry", res=[("tilew", "plain", "k"), ("tileg", "plain", "k"), ("blush", "plain", "k"), ("ink", "plain", "k"), ("tilew", "black", "k"), ("white", "plain", "k")], neon=True, fe=False, tank=False, tower=[("glass", "blue"), ("flat", "ink"), ("glass", "green"), ("flat", "tilew")]),
}
PARTS, CELLS = {}, {}
def cut(a, off=(0, 0, 0)):
    """Splits a volume into boxes that hug what is in it. A split must save 2,000 cells to be worth another placement."""
    q = np.argwhere(a > 0)
    if not len(q): return []
    lo, hi = q.min(0), q.max(0) + 1; a = a[tuple(slice(l, h) for l, h in zip(lo, hi))]; off = tuple(int(o + l) for o, l in zip(off, lo)); vol = a.size; best = None
    m = a > 0
    for ax in range(3):
        n = a.shape[ax]; o1, o2 = [k for k in range(3) if k != ax]; ext = []
        for d in (1, -1):                                                        # running bounding box from each end
            mm = m if d == 1 else np.flip(m, ax); e = []
            for o in (o1, o2):
                other = ({0, 1, 2} - {ax, o}).pop(); p = mm.any(axis=other); p = p if ax < o else p.T; c = np.logical_or.accumulate(p, 0); w = np.where(c.any(1), c.shape[1] - c[:, ::-1].argmax(1) - c.argmax(1), 0); e.append(w)
            ext.append(np.arange(1, n + 1) * e[0] * e[1])
        A, B = ext[0], ext[1][::-1]
        for k in range(1, n):
            v = int(A[k - 1] + B[k]); must = n > 64
            if must and not n / 4 < k < 3 * n / 4 and k > 64: continue
            if best is None or v < best[0]: best = (v, ax, k)
    big = [k for k in (0, 2) if a.shape[k] > 64]
    if big: ax = big[0]; k = min(64, a.shape[ax] // 2)
    elif best and vol - best[0] > 2000: _, ax, k = best
    elif vol > 24000: ax = int(np.argmax(a.shape)); k = a.shape[ax] // 2          # one placement is one stutter: keep each small enough for a phone
    else: return [(a, off)]
    s1 = [slice(None)] * 3; s2 = [slice(None)] * 3; s1[ax], s2[ax] = slice(0, k), slice(k, None); o2 = list(off); o2[ax] += k; return cut(a[tuple(s1)], off) + cut(a[tuple(s2)], tuple(o2))
def store(g, a=None, off=(0, 0, 0)):
    """Saves a grid and returns [structure name, x, y, z] for each box. Identical boxes are stored once."""
    a = (g.a if a is None else a).copy(); air = g.ix.get(AIR)
    if air is not None: b = a[:, G + 1:]; b[b == air] = 0                       # air above ground is left to the world
    out = []
    for q, o in cut(a, off):
        key = hashlib.md5(repr(q.shape).encode() + "|".join(str(g.pal[i]) for i in np.unique(q)).encode() + np.unique(q, return_inverse=True)[1].astype(np.int32).tobytes()).hexdigest()[:10]
        if key not in PARTS: PARTS[key] = save(q, g.pal, "p_" + key); CELLS[key] = (q, list(g.pal))
        out.append([key, *o])
    return out
def fresh(w=100, h=HT, d=64, o=0): C.NODES.clear(); C.LINKS.clear(); C.PLACES.clear(); C.SPOTS.clear(); C.KEEP.clear(); return Grid(w, h, d, o)
SHOPJOB = dict(deli=4, pizza=4, noodle=4, coffee=4, bakery=4, bar=4, diner=4)
def keepers(dx=0, dz=0): return [[SHOPJOB.get(k, 7), round(x + dx + .5, 1), y, round(z + dz + .5, 1), d] for k, x, y, z, d in C.KEEP]
def ground(style, par, v):
    """Road tile: avenue, street, crossing, pavements, signals, trees and street furniture."""
    old = C.AVE, C.STR, C.COL, C.ROW, C.PAR, C.TREE, C.SEED; g = fresh(TW, 40, TD); C.AVE, C.STR, C.COL, C.ROW, C.PAR, C.TREE, C.SEED = [0], [0], [24], [16], par, STYLE[style]["tree"], (style, par, v)
    try: C.roads(g); g.a[:, :G - 1] = 0; C.signals(g); C.furnish(g); g.connect(); return store(g)
    finally: C.AVE, C.STR, C.COL, C.ROW, C.PAR, C.TREE, C.SEED = old
def piece(style, faces, w, d, floors, k, shops=1):
    """One building standing on its lot, with a margin for what hangs over the pavement."""
    S = STYLE[style]; g = fresh(w + 4, 90, d + 4); r = rng(("pc", style, faces, w, k)); wall, cor, fr = S["res"][int(r.integers(len(S["res"])))] ; q = list(C.POOL); r.shuffle(q)
    building(g, 2, 2, w + 1, d + 1, faces, floors, wall, q[:shops], cor, fr, int(r.choice([2, 2, 3])), fe=int(r.integers(2)) if S["fe"] and floors < 8 and w >= 10 else None, seed=(style, faces, k), tank=S["tank"], trim=str(r.choice(["black", "green", "stone"])), band=int(r.choice([0, 3])), neon=S["neon"])
    if S["neon"] and k % 2: f = F(g, 2, 2, w + 1, d + 1, faces[0]); u = max(1, (f.U - 6) // 2); f.U > 7 and C.board(f, u, G + 1 + C.GH + floors * C.FH + 1, 1, ["news", "cola", "show", "halcyon"][k % 4])
    g.connect(); return dict(floors=floors, parts=store(g, off=(-2, 0, -2)), keep=keepers(-2, -2))
def library(style):
    """Lots: four corners 22 x 20, two mid-avenue 22 x 20, and row lots 13 (or 26) wide and 24 deep on both streets."""
    L = {}; k = 0
    for slot, f in (("nw", "wn"), ("sw", "ws"), ("ne", "en"), ("se", "es"), ("w", "w"), ("e", "e")): L[slot] = [piece(style, f, 22, 20, n, i, 1) for i, n in enumerate((4, 7) if len(f) == 1 else (4, 8))]
    for slot in "ns": L[slot] = [piece(style, slot, 13, 24, n, i, 1) for i, n in enumerate((3, 5, 6, 8))]; L[slot + "2"] = [piece(style, slot, 26, 24, 7, 9, 2)]
    return L
def tower(g, kind, col, x0, z0, x1, z1, h, steps):
    if kind == "glass": glass_tower(g, x0, z0, x1, z1, h, col, steps)
    elif kind == "deco": deco_tower(g, x0, z0, x1, z1, h, steps, col, spire=False, brass=col == "lime")
    else:                                                                        # slab block: balconied flats
        building(g, x0, z0, x1, z1, "nsew", h // 4 - 2, col, (), "plain", "k", 2, tank=False, band=1, inside=False)
        for f in "ns": fr = F(g, x0, z0, x1, z1, f); [fr.fill(u, G + 7 + q * 4, -1, u + 3, G + 7 + q * 4, -1, slab("smooth_stone")) for q in range(1, h // 4 - 2) for u in range(2, fr.U - 4, 6)]
def landmark(style, n):
    """A whole 96 x 60 block. Grid origin is the block's own corner."""
    S = STYLE[style]; g = fresh(100, HT, 64, 2); C.TREE = S["tree"]; T = S["tower"]; a, b = T[n % len(T)], T[(n + 1) % len(T)]; r = rng(("lm", style, n)); g.fill(0, G, 0, 95, G, 59, "hh:paver")
    try:
        if n < 2:
            h = 72 + 16 * n; tower(g, *a, 4, 4, 33, 33, h, ((h // 2, 3), (h * 3 // 4, 6)) if a[0] != "flat" else ()); tower(g, *b, 58, 24, 89, 55, h - 14, ((h // 2 - 6, 4),) if b[0] != "flat" else ()); [tree(g, x, z, r) for x, z in ((44, 8), (52, 8), (68, 8), (80, 8), (10, 46), (22, 46), (34, 46), (44, 46))]; fountain(g, 46, 28, 4); [g.set(x, G + 1, 40, H("seat", "n")) for x in range(38, 54) if x % 4 < 2]
        elif n == 2: park(g, 0, 0)
    finally: C.TREE = "oak"
    g.connect(); return store(g, off=(-2, 0, -2))
def common(n):
    """Blocks any city can have."""
    g = fresh(100, 60, 64, 2); r = rng(("cm", n)); g.fill(0, G, 0, 95, G, 59, "hh:paver")
    if n == "school":
        building(g, 0, 0, 95, 19, "nsew", 3, "red", (), "cream", "w", 3, tank=False); g.fill(0, G, 20, 95, G, 59, "hh:asphalt2"); C.TREE = "oak"
        for x0 in (4, 50):
            g.fill(x0, G, 28, x0 + 40, G, 52, "green_concrete"); g.walls(x0, G, 28, x0 + 40, G, 52, "white_concrete"); g.fill(x0 + 20, G, 28, x0 + 20, G, 52, "white_concrete")
            for x, d in ((x0 + 1, 1), (x0 + 39, -1)): g.fill(x, G + 1, 40, x, G + 4, 40, "hh:pole[minecraft:cardinal_direction=north]"); g.fill(x, G + 5, 39, x, G + 6, 41, "white_concrete"); g.set(x + d, G + 5, 40, "orange_concrete")
        g.walls(0, G + 1, 24, 95, G + 3, 59, "iron_bars"); g.fill(44, G + 1, 59, 50, G + 3, 59, AIR); g.fill(44, G + 1, 24, 50, G + 3, 24, AIR)
    elif n == "parking":
        g.fill(0, G, 0, 95, G, 59, "hh:asphalt"); [g.set(x, G, z, "hh:edge_z") for x in range(6, 92, 5) for z in [*range(4, 14), *range(24, 34), *range(46, 56)]]; g.walls(0, G + 1, 0, 95, G + 1, 59, "iron_bars")
        for x in (0, 95): g.fill(x, G + 1, 15, x, G + 1, 23, AIR); g.fill(x, G + 1, 35, x, G + 1, 45, AIR)
        for i, x in enumerate(range(8, 90, 5)):
            for z in (9, 29, 51): r.random() < .3 and C.SPOTS.append(["park", x + .5, G + 1, z + .5, "s" if z != 9 else "n"])
    elif n == "depot":
        g.fill(0, G, 0, 95, G, 59, "hh:asphalt2"); building(g, 4, 2, 47, 31, "sew", 1, "soot", (), "plain", "k", 3, tank=False); building(g, 52, 2, 91, 31, "sew", 1, "red", (), "plain", "k", 3, tank=True); cols = ["red", "blue", "green", "orange", "yellow", "light_gray"]
        for x0 in (4, 52):
            f = F(g, x0, 2, x0 + (43 if x0 == 4 else 39), 31, "s"); [f.fill(u, G + 1, 0, u + 5, G + 4, 0, "hh:shutter" if u % 3 else "hh:shutter_tag") for u in range(3, f.U - 8, 9)]
        for i in range(26): x, z = 4 + (i % 9) * 10, 38 + (i // 9) * 7; h = int(r.integers(1, 4)); [g.fill(x, G + 1 + 3 * q, z, x + 8, G + 3 + 3 * q, z + 2, str(r.choice(cols)) + "_concrete") for q in range(h)]
    elif n == "market":
        g.fill(0, G, 0, 95, G, 59, "hh:paver"); C.TREE = "oak"; [tree(g, x, z, r) for x in range(6, 92, 12) for z in (4, 55)]
        for i, x in enumerate(range(8, 86, 9)):
            for z in (14, 26, 38, 48): c = ["red", "green", "blue", "yellow"][(i + z) % 4]; [g.fill(x + a, G + 1, z + b, x + a, G + 3, z + b, "spruce_fence") for a in (0, 5) for b in (0, 3)]; [g.fill(x + a, G + 4, z, x + a, G + 4, z + 3, f"{c}_wool" if a % 2 else "white_wool") for a in range(6)]; [g.set(x + a, G + 1, z + 3, H("planter", "s") if (a + i) % 3 else "barrel[facing_direction=1,open_bit=false]") for a in range(1, 5)]
        fountain(g, 47, 33, 3)
    elif n == "hospital": hospital(g, 0, 0)
    elif n == "works": works(g, 0, 0)
    g.connect(); return store(g, off=(-2, 0, -2)), [[s[0], *s[1:]] for s in C.SPOTS if s[0].startswith("park")]
def river(kind, par):
    """Edge of a city. The world's own water shows where the block would be; roads cross it on bridges. The towers stand
    outside the railings, so the pavements stay clear."""
    old = C.AVE, C.STR, C.COL, C.ROW, C.PAR, C.SEED; g = fresh(TW, 40, TD); C.AVE, C.STR, C.COL, C.ROW, C.PAR, C.SEED = [0], [0], [24], [16], par, ("rv", kind, par)
    try: C.roads(g); g.a[:, :G - 1] = 0; C.signals(g)
    finally: C.AVE, C.STR, C.COL, C.ROW, C.PAR, C.SEED = old
    g.a[24:, :, 16:] = 0; RL = lambda x, z, d: g.get(x, G + 1, z) in (None, AIR) and g.set(x, G + 1, z, H("rail", d))
    for x in range(24, TW): RL(x, 15, "n"); kind != "z" and RL(x, 0, "s")
    for z in range(16, TD): RL(23, z, "w"); kind != "x" and RL(0, z, "e")
    g.connect(); out = store(g); b = Grid(TW + 4, 70, TD + 4, 2); ST, CB = "hh:w_lime", "hh:steel"
    if kind in ("x", "c"):                                                       # street crosses eastwards: a long low bridge
        for x in (30, 72, 112):
            for z in (-2, 16): b.fill(x, 0, z, x + 3, G + 13, z + 1, ST)
            b.fill(x, G + 11, -2, x + 3, G + 13, 17, ST); b.fill(x, G + 14, -2, x + 3, G + 14, 17, "hh:st_lime"); b.fill(x, 0, 0, x + 3, G - 2, 15, "stone"); g2 = x + 1; b.fill(g2, G + 10, 7, g2, G + 10, 7, "lantern[hanging=true]")
        for x in range(24, TW):
            a, e = (-6, 30) if x < 30 else (33, 72) if x < 72 else (75, 112) if x < 112 else (115, 151); t = (x - a) / (e - a); y = G + 3 + round(9 * (2 * t - 1) ** 2)
            for z in (-1, 16):
                if b.get(x, y, z) in (None, AIR): b.set(x, y, z, CB); b.fill(x, G - 1, z, x, G, z, CB); x % 4 == 0 and b.fill(x, G + 1, z, x, y - 1, z, "iron_bars")
    if kind in ("z", "c"):                                                       # avenue crosses southwards on tall stone towers
        for z in (24, 64):
            for x in (-2, 24): b.fill(x, 0, z, x + 1, G + 34, z + 3, ST)
            b.fill(0, 0, z, 23, G - 2, z + 3, "stone")
            for y0 in (14, 30): b.fill(-2, G + y0, z, 25, G + y0 + 4, z + 3, ST); [b.fill(u, G + y0 - k, z, u, G + y0, z + 3, ST) for q, k in enumerate((4, 3, 2, 1, 1)) for u in (q, 23 - q)]
            b.fill(-2, G + 35, z, 25, G + 35, z + 3, "hh:st_lime")
        for z in range(16, TD):
            y = G + 32 - (24 - z) * 3 if z < 24 else G + 3 + round(29 * ((z - 45.5) / 20) ** 2) if 27 < z < 64 else G + 32 - (z - 67) * 3 if z > 67 else 0
            for x in (-1, 24):
                if y and b.get(x, max(G + 1, y), z) in (None, AIR): y = max(G + 1, y); b.set(x, y, z, CB); b.fill(x, G - 1, z, x, G, z, CB); z % 4 == 0 and y > G + 2 and b.fill(x, G + 1, z, x, y - 1, z, "iron_bars")
    b.connect(); return out + store(b, off=(-2, 0, -2))
def lab():
    """The same laboratory as a kit: 44 x 34 with its own yard, put down in front of whoever unrolls it."""
    g = fresh(46, 24, 36); g.fill(0, G, 0, 43, G, 33, "hh:yard_floor"); C.unit9(g, 2, 2, 41, 31); g.connect(); n = store(g); P = C.PLACES; return dict(size=[44, 12, 34], parts=n, spawn=[P["lab_spawn"][0] + .5, G + 1, P["lab_spawn"][2] + .5], door=[P["lab0"][0] + .5, G + 1, P["lab0"][2] + .5])
def core():
    g, sig, lanes, nxt, bays = C.build(); bad = check(g); f = lambda v: [round(q + .5, 2) if i != 1 else q for i, q in enumerate(v)] if isinstance(v, tuple) else v
    # river wall: the core keeps its own full depth because the subway lies under the square
    P = {k: f(v) for k, v in C.PLACES.items()}; keep = keepers(); spots = list(C.SPOTS); g.connect(); tiles = {}
    for i in range(3):
        for j in range(4):
            a = g.a[i * TW:(i + 1) * TW, :, j * TD:(j + 1) * TD].copy(); sub = (i, j) == (1, 1)
            if not sub: a[:, :G - 1] = 0
            tiles[f"{i},{j}"] = store(g, a)
    yc = C.PLACES["yard_centre"]; return g, bad, dict(tiles=tiles, places=P, keep=keep, spots=spots, dummies=[[yc[0] + a + .5, G + 1, yc[2] + b + .5] for a, b in ((-4, -4), (0, -4), (4, -4), (0, 3), (-6, 5), (6, 5), (-14, 0), (14, 0))])
def emit(styles=None):
    PARTS.clear(); CELLS.clear(); shutil.rmtree(BP / "structures" / NS, ignore_errors=True); g, bad, D = core(); L = {}
    for s in styles or STYLE: L[s] = dict(ground=[[ground(s, p, v) for v in range(2)] for p in (0, 1)], lots=library(s), marks=[landmark(s, n) for n in range(3)])
    cm = {n: dict(zip(("parts", "spots"), common(n))) for n in ("school", "parking", "depot", "market", "hospital")}; rv = {f"{k}{p}": river(k, p) for k in "xzc" for p in (0, 1)}
    data = dict(ground=G, tile=[TW, TD], core=D, styles=L, common=cm, river=rv, lab=lab()); p = ROOT / "tools" / "scripts" / "data" / "city.js"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text("// Generated by tools/hh/metro.py. Do not edit.\nexport const CITY = " + json.dumps(data, separators=(",", ":")) + ";\n")
    return dict(structures=len(PARTS), megabytes=round(sum(PARTS.values()) / 1e6, 1), data_kb=p.stat().st_size // 1024, bad=bad), g
def compose(i0, j0, nx, nz):
    """Puts tiles together the way the game does, from the same plan.js. Used by the preview."""
    import subprocess
    js = f"import {{plan}} from './plan.js';const o=[];for(let i={i0};i<{i0 + nx};i++)for(let j={j0};j<{j0 + nz};j++)o.push([i-{i0},j-{j0},plan(i,j)]);console.log(JSON.stringify(o))"; T = json.loads(subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT / "tools" / "scripts", capture_output=True, text=True, check=True).stdout)
    g = Grid(nx * TW, HT, nz * TD); g.a[:, 1:G - 1] = g.id("water"); g.a[:, 0] = g.id("sand"); kinds = {}
    for i, j, p in T:
        kinds[f"{i + i0},{j + j0}"] = p["kind"] + ":" + p["style"]
        for n, x, y, z in p["parts"]:
            q, pal = CELLS[n]; m = np.array([0] + [g.id(b) for b in pal[1:]]); q = m[q]; X, Z = i * TW + x, j * TD + z; a, c = max(0, -X), max(0, -Z); q = q[a:, :, c:]; X, Z = X + a, Z + c; t = g.a[X:X + q.shape[0], y:y + q.shape[1], Z:Z + q.shape[2]]; q = q[:t.shape[0], :, :t.shape[2]]; k = q > 0; t[k] = q[k]
    return g, kinds

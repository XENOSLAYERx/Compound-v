"""Turns the generated city into one lit mesh for preview/city.cjs. Usage: python3 city_mesh.py <vanilla resource_pack> <out dir>
Vanilla tiles are only read here to stand in for vanilla blocks in the preview; they are never shipped."""
import sys, json, re; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np; from PIL import Image
from hh import city, blocks, core, metro
from hh.vehicles import SPEC, SEDANS
VAN, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
js = lambda p: json.loads(re.sub(r"(?m)^\s*//.*$", "", p.read_text())); TT = js(VAN / "textures/terrain_texture.json")["texture_data"]; BJ = js(VAN / "blocks.json")
blocks.defs(); r, g = metro.emit(); print(r); WHERE = list(map(int, sys.argv[3].split(","))) if len(sys.argv) > 3 else None
if WHERE: g, kd = metro.compose(*WHERE); print(kd)
a = g.a; pal = g.pal
imgs, slot = [], {}
def tex(p, tint=None):
    k = (str(p), tint)
    if k not in slot:
        im = Image.open(p).convert("RGBA"); im = im.crop((0, 0, im.width, min(im.height, im.width))); q = np.array(im).astype(float)
        if tint: q[..., :3] = q[..., :3].mean(-1, keepdims=True) * np.array(tint)
        slot[k] = len(imgs); imgs.append(Image.fromarray(q.clip(0, 255).astype("uint8")).resize((32, 32), 0))
    return slot[k]
def vt(k, tint=None):
    t = TT.get(k)
    if not t: return None
    t = t["textures"]; t = t[0] if isinstance(t, list) else t; t = t["path"] if isinstance(t, dict) else t; p = VAN / (t + ".png")
    if not p.exists(): p = VAN / (t + ".tga")
    return tex(p, tint) if p.exists() else None
FACE = ["east", "west", "up", "down", "south", "north"]; DIR = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; SH = [.8, .76, 1.0, .5, .92, .66]
GLOW = re.compile(r"sea_lantern|froglight|lantern\[|redstone_lamp|hh:win\w_l|_l$|hh:bb_|hh:sg_|slag_hot"); kinds, geos = {}, {}
for i, b in enumerate(pal):
    if not b or b == "air": continue
    n = b.split("[")[0]; st = dict(kv.split("=") for kv in (re.search(r"\[(.*)\]", b) or [0, ""])[1].split(",") if kv)
    if n.startswith("hh:"):
        c = json.loads((core.BP / "blocks" / f"{n[3:]}.json").read_text())["minecraft:block"]["components"]; m = c["minecraft:material_instances"]; f = lambda k: tex(core.RP / "textures/hh/blocks" / (m[k]["texture"][3:] + ".png"))
        if c["minecraft:geometry"] != "minecraft:geometry.full_block": geos.setdefault(n[3:], []).append((i, st.get("minecraft:cardinal_direction", "north"))); continue
        t = [f("*")] * 6
        for q, w in enumerate(FACE):
            if w in m: t[q] = f(w)
        if "north" in m and "minecraft:cardinal_direction" in st: t = [f("*")] * 6; t[FACE.index(st["minecraft:cardinal_direction"])] = f("north")
        kinds[i] = (t, [(0, 0, 0, 1, 1, 1)], True, n); continue
    cam = re.sub(r"_(\w)", lambda q: q[1].upper(), n); B = BJ.get(n, BJ.get(cam, {})).get("textures", "stone"); tint = (.45, .72, .3) if "leaves" in n else None
    if B == "stone" and n not in ("stone",): print("no tile for", n)
    if isinstance(B, str): t = [vt(B, tint)] * 6
    else: s = B.get("side") or B.get("south") or B.get("all") or "stone"; t = [vt(B.get(w) or s) for w in ("east", "west", "up", "down", "south", "north")]
    if n == "grass_block": t[2] = vt("grass_top", (.5, .82, .34))
    if n.startswith("water"): t = [vt("still_water_grey", (.3, .5, .85))] * 6
    if n in ("short_grass",): t = [vt("tallgrass", (.5, .82, .34)) or vt("short_grass", (.5, .82, .34))] * 6
    t = [q if q is not None else vt("stone") for q in t]; bx = [(0, 0, 0, 1, 1, 1)]; y = lambda k: st.get("minecraft:connection_" + k) == "true"
    if "_stairs" in n: u = st["upside_down_bit"] == "true"; w = int(st["weirdo_direction"]); p, e = (0, .5) if u else (.5, 1); bx = [(0, .5 if u else 0, 0, 1, 1 if u else .5, 1), [(.5, p, 0, 1, e, 1), (0, p, 0, .5, e, 1), (0, p, .5, 1, e, 1), (0, p, 0, 1, e, .5)][w]]
    elif "_slab" in n: bx = [(0, .5, 0, 1, 1, 1) if "top" in b else (0, 0, 0, 1, .5, 1)]
    elif n == "ladder": bx = [{5: (0, 0, 0, .08, 1, 1), 4: (.92, 0, 0, 1, 1, 1), 3: (0, 0, 0, 1, 1, .08), 2: (0, 0, .92, 1, 1, 1)}[int(st["facing_direction"])]]
    elif n.endswith(("bars", "pane", "fence")): bx = [(.44, 0, .44, .56, 1, .56)] + [q for k, q in (("east", (.5, 0, .46, 1, 1, .54)), ("west", (0, 0, .46, .5, 1, .54)), ("north", (.46, 0, 0, .54, 1, .5)), ("south", (.46, 0, .5, .54, 1, 1))) if y(k)]
    elif "chain" in n: bx = [(.45, 0, .45, .55, 1, .55)]
    elif n == "lantern": bx = [(.31, .06, .31, .69, .5, .69)]
    elif n == "heavy_core": bx = [(.25, 0, .25, .75, .5, .75)]
    elif n.startswith("water"): bx = [(0, 0, 0, 1, .88, 1)]
    elif n in ("poppy", "dandelion", "short_grass"): bx = [(.05, 0, .5, .95, .9, .501), (.5, 0, .05, .501, .9, .95)]
    kinds[i] = (t, bx, len(bx) == 1 and bx[0] == (0, 0, 0, 1, 1, 1), n)
opq = np.zeros(len(pal), bool); see = np.zeros(len(pal), bool)
for i, (t, bx, full, n) in kinds.items(): opq[i] = full and n not in ("glass", "hh:glazing") and "leaves" not in n; see[i] = full and not opq[i]
pad = np.pad(a, 1); O = opq[pad]; P, T_, C = [], [], []; COR = {0: [(1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)], 1: [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], 2: [(0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)], 3: [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], 4: [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], 5: [(1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)]}
tid = np.zeros((len(pal), 6), int); glow = np.zeros(len(pal), bool)
for i, (t, bx, full, n) in kinds.items(): tid[i] = t; glow[i] = bool(GLOW.search(pal[i]))
def quad(pos, box, f, ids):
    """pos: (n,3) cells; box in cell units; f: face index."""
    lo, hi = np.array(box[:3]), np.array(box[3:]); c = np.array(COR[f]); v = np.where(c, hi, lo); P.append((pos[:, None] + v[None]).astype(np.float32)); u = {0: 1 - v[:, 2], 1: v[:, 2], 2: v[:, 0], 3: v[:, 0], 4: v[:, 0], 5: 1 - v[:, 0]}[f]; w = 1 - v[:, 2] if f in (2, 3) else v[:, 1]
    k = tid[ids, f]; T_.append(np.stack([k[:, None] + 0 * u[None], u[None] + 0 * k[:, None], w[None] + 0 * k[:, None]], -1).astype(np.float32)); d = np.array(DIR[f]); ax = [i for i in range(3) if d[i] == 0]; ao = np.zeros((len(pos), 4))
    for q in range(4):
        s = 2 * c[q] - 1; e1, e2 = np.zeros(3, int), np.zeros(3, int); e1[ax[0]], e2[ax[1]] = s[ax[0]], s[ax[1]]; at = lambda o: O[tuple((pos + 1 + d + o).T)]; A, B, D = at(e1), at(e2), at(e1 + e2); ao[:, q] = np.where(A & B, 0, 3 - A - B - (D * 1))
    sh = SH[f] * np.array([.5, .7, .86, 1])[ao.astype(int)]; sh[glow[ids]] = 1.05; C.append((np.clip(sh, 0, 1.2) * 200).astype(np.uint8))
ids_full = opq | see; A = pad[1:-1, 1:-1, 1:-1]
for f, d in enumerate(DIR):
    nb = pad[1 + d[0]:pad.shape[0] - 1 + d[0], 1 + d[1]:pad.shape[1] - 1 + d[1], 1 + d[2]:pad.shape[2] - 1 + d[2]]; m = ids_full[A] & ~opq[nb] & ~(see[A] & (A == nb)); 
    if f == 3: m[:, 0] = False
    m[:, :city.G - 7] &= f == 2; p = np.argwhere(m); quad(p, (0, 0, 0, 1, 1, 1), f, A[tuple(p.T)])
n_full = sum(map(len, P))
for i, (t, bx, full, n) in kinds.items():
    if full: continue
    p = np.argwhere(a == i); ids = np.full(len(p), i)
    for b in bx: [quad(p, b, f, ids) for f in range(6)]
P, T_, C = np.concatenate(P), np.concatenate(T_), np.concatenate(C); N = int(np.ceil(np.sqrt(len(imgs)))); S = 34; gl = T_[:, 0, 0] == slot.get((str(core.RP / 'textures/hh/blocks/glazing.png'), None), -1); order = np.argsort(gl, kind='stable'); P, T_, C = P[order], T_[order], C[order]; at = Image.new("RGBA", (N * S, N * S))
for i, im in enumerate(imgs): big = Image.new("RGBA", (S, S)); big.paste(im.resize((S, S), 0)); big.paste(im, (1, 1)); at.paste(big, (i % N * S, i // N * S))
at.save(OUT / "atlas.png"); k = T_[..., 0].astype(int); uv = np.stack([(k % N * S + 1 + T_[..., 1] * 32) / (N * S), 1 - (k // N * S + 1 + (1 - T_[..., 2]) * 32) / (N * S)], -1).astype(np.float32)
P.reshape(-1, 3).tofile(OUT / "pos.bin"); uv.reshape(-1, 2).tofile(OUT / "uv.bin"); np.repeat(C.reshape(-1, 1), 4, 1).tofile(OUT / "col.bin"); inst = {n: [[*p.tolist(), y] for i, y in L for p in np.argwhere(a == i)] for n, L in geos.items()}
R = np.random.default_rng(5); D = json.loads((core.ROOT / "tools/scripts/data/city.js").read_text().split("CITY = ")[1].rstrip(";\n")); YAW = dict(n=0, e=-np.pi / 2, s=np.pi, w=np.pi / 2); ents = []
pick = lambda: str(R.choice(["taxi", "sedan", "sedan", "sedan", "suv", "van"], p=[.2, .2, .2, .15, .17, .08]))
def add(k, x, y, z, w): t = f"vehicle_{k}" + (f"_{R.choice(list(SEDANS))}" if k == "sedan" else ""); ents.append([f"vehicle_{k}", t, x, y, z, w])
NX, NZ = a.shape[0] // metro.TW, a.shape[2] // metro.TD; free = lambda x, z: 0 <= x < a.shape[0] and 0 <= z < a.shape[2] and pal[a[int(x), city.G + 1, int(z)]] in (None, "air")
for i in range(NX):
    for j in range(NZ):
        X, Z = i * metro.TW, j * metro.TD
        for z in range(24, 68, 7):
            for x, d in ((5.1, "s"), (18.9, "n")): R.random() < .55 and free(X + x, Z + z) and add(pick(), X + x, city.G + 1, Z + z + .5, YAW[d])
        for x in range(32, 112, 7):
            for z in (4.1, 11.9): R.random() < .5 and free(X + x, Z + z) and add(pick(), X + x + .5, city.G + 1, Z + z, YAW["e" if (j + (WHERE or [0, 0])[1]) % 2 == 0 else "w"])
        for x, d in ((7, "s"), (10, "s"), (13.6, "n"), (17, "n")): add(pick(), X + x, city.G + 1, Z + 22 + R.random() * 46, YAW[d])
for s in D["core"]["spots"] if not WHERE else []:
    if s[0].startswith("park_"): add(s[0][5:], s[1], s[2], s[3], YAW[s[4]])
json.dump(dict(glass=int(gl.sum()), quads=len(P), full=n_full, inst=inst, ents=ents), open(OUT / "scene.json", "w")); print("quads", len(P), "textures", len(imgs), "models", sum(map(len, inst.values())), "vehicles", len(ents))

"""Twelve Manhattan-style blocks, generated in code and saved as .mcstructure pieces.
x runs west to east, z runs north to south. Avenues run north-south (24 wide), streets east-west (16 wide).
G is the street surface; feet stand at G + 1. Proportions follow photographs: tall narrow windows set close, bracketed cornices,
iron fire escapes over shopfronts, water tanks on every other roof."""
import math, re, shutil
from .core import *
from . import nbt
from .cityblocks import WALLS, SHOPS
G, FH, VERSION = 8, 4, 18168865
W, HT, D = 384, 176, 320
AVE, STR = [0, 120, 240, 360], [0, 76, 152, 228, 304]                       # west / north edges
COL, ROW = [24, 144, 264], [16, 92, 168, 244]                              # block origins, each 96 x 60
SNAME, ANAME = ["orchard", "mercer", "greene", "canal", "vine"], ["1av", "2av", "parkav", "3av"]
CARD = dict(n="north", s="south", e="east", w="west"); AIR = "air"
SOFT = ("air", "ladder", "carpet", "lantern", "iron_bars", "_pane", "chain", "slab", "stairs", "fence", "hh:fe_", "hh:cor_", "hh:awn_", "hh:pole", "hh:cobra", "hh:mast", "hh:signal", "hh:st_", "hh:lamp_", "hh:oneway", "hh:rack", "hh:planter", "hh:bench", "hh:centrifuge", "hh:hydrant", "hh:mailbox", "hh:bin", "hh:bags", "hh:seat", "hh:globe", "hh:ac", "hh:vent", "hh:steam", "hh:cart", "hh:umbrella", "hh:newsbox", "hh:table_", "hh:drip", "hh:neon", "hh:shelter", "heavy_core", "poppy", "dandelion", "short_grass", "bluet", "tulip")
STONE_ST = tuple("hh:st_" + n for n in WALLS)
def solidb(b): return b is not None and (b in STONE_ST or not any(b == k or k in b for k in SOFT) or b.startswith("grass"))
class Grid:
    def __init__(s, w, h, d, o=0): s.o = o; s.size = (w, h, d); s.a = np.zeros((w, h, d), np.int32); s.pal = [None]; s.ix = {None: 0}
    def id(s, b):
        if b not in s.ix: s.ix[b] = len(s.pal); s.pal.append(b)
        return s.ix[b]
    def set(s, x, y, z, b): x, z = x + s.o, z + s.o; assert 0 <= x < s.size[0] and 0 <= y < s.size[1] and 0 <= z < s.size[2], (x, y, z, b); s.a[x, y, z] = s.id(b)
    def get(s, x, y, z): x, z = x + s.o, z + s.o; return s.pal[s.a[x, y, z]] if 0 <= x < s.size[0] and 0 <= y < s.size[1] and 0 <= z < s.size[2] else None
    def fill(s, x0, y0, z0, x1, y1, z1, b): o = s.o; x0, x1, z0, z1 = x0 + o, x1 + o, z0 + o, z1 + o; s.a[min(x0, x1):max(x0, x1) + 1, min(y0, y1):max(y0, y1) + 1, min(z0, z1):max(z0, z1) + 1] = s.id(b)
    def walls(s, x0, y0, z0, x1, y1, z1, b): s.fill(x0, y0, z0, x1, y1, z0, b); s.fill(x0, y0, z1, x1, y1, z1, b); s.fill(x0, y0, z0, x0, y1, z1, b); s.fill(x1, y0, z0, x1, y1, z1, b)
    def connect(s):
        """Panes, bars and fences store their connections as states since 1.26."""
        ids = [i for i, b in enumerate(s.pal) if b and b.split("[")[0].endswith(("_pane", "iron_bars", "_fence"))]
        for x, y, z in np.argwhere(np.isin(s.a, ids)):
            n = s.pal[s.a[x, y, z]].split("[")[0]; con = {}
            for k, dx, dz in (("east", 1, 0), ("north", 0, -1), ("south", 0, 1), ("west", -1, 0)): q = s.get(x + dx - s.o, y, z + dz - s.o); con[k] = bool(q) and (q.split("[")[0].endswith(("_pane", "iron_bars", "_fence")) or solidb(q))
            s.a[x, y, z] = s.id(n + "[" + ",".join(f"minecraft:connection_{k}={str(v).lower()}" for k, v in con.items()) + "]")
def parse(b):
    m = re.match(r"([\w:]+)(?:\[(.*)\])?$", b); n = m[1] if ":" in m[1] else "minecraft:" + m[1]; st = {}
    for kv in (m[2] or "").split(","):
        if kv: k, v = kv.split("="); st[k] = {"true": True, "false": False}.get(v, int(v) if v.lstrip("-").isdigit() else v)
    return n, st
def save(a, pal, name):
    """One .mcstructure. Cells never written stay as they are in the world."""
    u, inv = np.unique(a, return_inverse=True); lut, out = np.full(len(u), -1, np.int32), []
    for i, q in enumerate(u):
        if q: n, st = parse(pal[q]); lut[i] = len(out); out.append({"name": n, "states": st, "version": VERSION})
    data = {"format_version": 1, "size": list(a.shape), "structure": {"block_indices": [nbt.IntList(lut[inv.ravel()].tolist()), nbt.IntList([-1] * a.size)], "entities": [], "palette": {"default": {"block_palette": out, "block_position_data": {}}}}, "structure_world_origin": [0, 0, 0]}
    p = BP / "structures" / NS / f"{name}.mcstructure"; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(nbt.dump(data)); return p.stat().st_size
slab = lambda k, top=False: f"{k}_slab[minecraft:vertical_half={'top' if top else 'bottom'}]"
log = lambda k, a="y": f"{k}[pillar_axis={a}]"
LAMP, LEAF = "lantern[hanging=true]", "oak_leaves[persistent_bit=true,update_bit=false]"

class F:
    """A wall seen from the street: u runs left to right, v runs into the building, front looks out."""
    TURN = dict(s=((1, 0), (0, -1), dict(front="s", back="n", left="w", right="e")), n=((-1, 0), (0, 1), dict(front="n", back="s", left="e", right="w")), e=((0, -1), (-1, 0), dict(front="e", back="w", left="s", right="n")), w=((0, 1), (1, 0), dict(front="w", back="e", left="n", right="s")))
    def __init__(s, g, x0, z0, x1, z1, f):
        s.g, s.f = g, f; s.du, s.dv, s.dir = s.TURN[f]; s.o = dict(s=(x0, z1), n=(x1, z0), e=(x1, z1), w=(x0, z0))[f]; s.U = (x1 - x0 if f in "ns" else z1 - z0) + 1; s.V = (z1 - z0 if f in "ns" else x1 - x0) + 1
    def at(s, u, v): return s.o[0] + u * s.du[0] + v * s.dv[0], s.o[1] + u * s.du[1] + v * s.dv[1]
    def set(s, u, y, v, b): x, z = s.at(u, v); s.g.set(x, y, z, b)
    def get(s, u, y, v): x, z = s.at(u, v); return s.g.get(x, y, z)
    def fill(s, u0, y0, v0, u1, y1, v1, b): x0, z0 = s.at(u0, v0); x1, z1 = s.at(u1, v1); s.g.fill(x0, y0, z0, x1, y1, z1, b)
    def H(s, n, d="front"): return f"hh:{n}[minecraft:cardinal_direction={CARD[s.dir[d]]}]"
    def stair(s, k, up="back", flip=False): return f"{k}_stairs[weirdo_direction={dict(e=0, w=1, s=2, n=3)[s.dir[up]]},upside_down_bit={'true' if flip else 'false'}]"
    def ladder(s, out="front"): return f"ladder[facing_direction={dict(n=2, s=3, w=4, e=5)[s.dir[out]]}]"
NODES, LINKS, PLACES, SPOTS, KEEP = {}, [], {}, [], []
def pt(fr, u, v, y=G + 1): x, z = fr.at(u, v); return (x, y, z)

# ---- walls -----------------------------------------------------------------------------------------------------------
def upper(fr, u0, u1, y, floors, wall, frame="w", pat=2, r=None, top="", band=0):
    """Rows of sash windows. pat 2: window, pier; 3: pair of windows, pier; 4: single window, wide pier."""
    n = u1 - u0 + 1; W_, S, L, B = (f"hh:{k}_{wall}" for k in ("w", "si", "li", "st")); fr.fill(u0, y, 0, u1, y + floors * FH - 1, 0, W_); off = 1 + ((n - 1) % pat) // 2; cols = [u for u in range(u0 + 1, u1) if ((u - u0 - off) % pat == 0 or (pat == 3 and (u - u0 - off) % 3 == 1))]
    for f in range(floors):
        b = y + f * FH
        for u in cols:
            k = "llddcbbdcd"[int(r.integers(10))]; fr.set(u, b, 0, S); fr.set(u, b + 1, 0, f"hh:win{frame}_{k}b"); fr.set(u, b + 2, 0, f"hh:win{frame}_{k}t"); fr.set(u, b + 3, 0, L)
        if band and f and f % band == 0: fr.fill(u0, b, 0, u1, b, 0, B)
    return cols
def crown(fr, u0, u1, y, wall, cor):
    """Bracketed cornice hung in front of the wall top, with a stone cap behind it. Other cities use gables or a plain cap."""
    if cor == "plain": fr.fill(u0, y, 0, u1, y + 1, 0, f"hh:st_{wall}"); return
    if cor == "gable":
        n = u1 - u0 + 1; h = min(9, (n + 1) // 2); k = n / 2; TL = "deepslate_tiles" if n % 2 else "brick_block"
        for i in range(h):
            a, b = u0 + round(i * k / h), u1 - round(i * k / h)
            if a > b: break
            fr.fill(a, y + i, 0, b, y + i, 0, f"hh:w_{wall}"); fr.set(a, y + i, 0, f"hh:st_{wall}"); fr.set(b, y + i, 0, f"hh:st_{wall}")
            for u in (a, b): fr.fill(u, y + i, 1, u, y + i, min(fr.V - 1, 14), TL)
        m = u0 + n // 2; fr.set(m, y + 1, 0, "hh:wink_lb"); fr.set(m, y + 2, 0, "hh:wink_lt"); fr.fill(u0, y, min(fr.V - 1, 14), u1, y, min(fr.V - 1, 14), f"hh:w_{wall}")
        for i in range(1, h): a, b = u0 + round(i * k / h), u1 - round(i * k / h); a <= b and fr.fill(a, y + i, min(fr.V - 1, 14), b, y + i, min(fr.V - 1, 14), f"hh:w_{wall}")
        return
    fr.fill(u0, y, 0, u1, y, 0, f"hh:w_{wall}"); fr.fill(u0, y + 1, 0, u1, y + 1, 0, f"hh:st_{wall}"); [fr.set(u, y, -1, fr.H("cor_" + cor)) for u in range(u0, u1 + 1)]
def escape(fr, u0, y, floors, roof):
    """Zigzag fire escape, six wide, with a drop ladder to the pavement and a ladder on to the roof."""
    for f in range(floors):
        b = y + f * FH; right = f % 2 == 0; last = f == floors - 1; row = ["fe_end_l", "fe_deck", "fe_rail" if f else "fe_deck", "fe_rail" if f else "fe_deck", "fe_deck", "fe_end_r"]
        if not last: row[5 if right else 0] = "fe_up_r" if right else "fe_up_l"
        for i, n in enumerate(row): fr.set(u0 + i, b, -1, fr.H(n))
        if not last: [fr.set(u0 + (5 - i if right else i), b + i, -1, fr.H("fe_run_l" if right else "fe_run_r")) for i in (1, 2, 3)]
        else: a = u0 if right else u0 + 5; [fr.set(a, h, -1, fr.ladder()) for h in range(b + 1, roof + 2)]
    fr.set(u0 + 1, y, -1, fr.ladder()); [fr.set(u0 + 1, h, -1, fr.ladder()) for h in range(G + 3, y)]
def roof(g, x0, z0, x1, z1, y, r, tank=True, pale=None):
    """Tar or silver roof, parapet, and the clutter that makes a skyline."""
    g.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, "hh:roof_silver" if (pale if pale is not None else r.random() < .5) else "hh:roof_tar"); w, d = x1 - x0, z1 - z0
    if w < 8 or d < 8: return
    bx, bz = x0 + 2, z0 + 2; g.fill(bx, y + 1, bz, bx + 2, y + 3, bz + 3, "hh:w_soot"); g.fill(bx, y + 4, bz, bx + 2, y + 4, bz + 3, "hh:roof_tar"); g.set(bx + 1, y + 1, bz + 3, "hh:door_b"); g.set(bx + 1, y + 2, bz + 3, "hh:door_t")
    if tank and w >= 11 and d >= 11: water(g, x1 - 5, z0 + 5, y)
    for _ in range(int(w * d / 90) + 1):
        x, z = int(r.integers(x0 + 6, x1 - 1)), int(r.integers(z0 + 8, z1 - 1)) if d > 11 else z1 - 2
        if g.get(x, y + 1, z) in (None, AIR): g.set(x, y + 1, z, "hh:vent[minecraft:cardinal_direction=north]")
    if r.random() < .5: x, z = x0 + 2, z1 - 3; g.fill(x, y + 1, z, x + 1, y + 3, z, "hh:w_red"); g.fill(x, y + 4, z, x + 1, y + 4, z, "hh:st_soot")
def water(g, cx, cz, y):
    """Timber water tank on a steel frame."""
    for sx in (-1, 1):
        for sz in (-1, 1): g.fill(cx + sx * 1, y + 1, cz + sz * 1, cx + sx * 1, y + 3, cz + sz * 1, "hh:steel")
    for x in range(-3, 4):
        for z in range(-3, 4):
            d = math.hypot(x, z)
            if d < 2.7: g.fill(cx + x, y + 4, cz + z, cx + x, y + 4, cz + z, "dark_oak_planks"); g.fill(cx + x, y + 5, cz + z, cx + x, y + 9, cz + z, "hh:tank")
            for h, q in ((10, 2.7), (11, 1.8), (12, .5)): d < q and g.set(cx + x, y + h, cz + z, "dark_oak_planks" if h < 12 else slab("dark_oak"))

# ---- shops -----------------------------------------------------------------------------------------------------------
GH = 6                                                                       # ground floor height, sign included
def front(fr, u0, u1, shop, wall, trim="black", depth=10, inside=True, ladder_u=None):
    """Shopfront between u0 and u1: bulkhead, glass, awning, lit sign, and a furnished room behind it."""
    n = u1 - u0 + 1; TR = {"black": "hh:w_soot", "green": "hh:shed", "brass": "hh:halcyon_brass", "stone": f"hh:st_{wall}"}[trim]; y = G + 1
    fr.fill(u0, y, 0, u1, y + 4, 0, TR); fr.fill(u0 + 1, y, 0, u1 - 1, y, 0, f"hh:st_{wall}"); fr.fill(u0 + 1, y + 1, 0, u1 - 1, y + 2, 0, "hh:glazing"); fr.fill(u0 + 1, y + 3, 0, u1 - 1, y + 3, 0, TR); m = u0 + n // 2; dw = 1 if n < 9 else 2; da = m - dw + 1 if dw > 1 else m; fr.fill(da, y, 0, da + dw - 1, y + 2, 0, AIR)
    a = SHOPS[shop][3]; s0 = u0 + (n - 3) // 2; [fr.set(s0 + i, y + 4, 0, fr.H(f"sg_{shop}_{i}")) for i in range(3)]
    if a: [fr.set(u, y + 3, -1, fr.H("awn_" + a)) for u in range(u0, u1 + 1) if u != ladder_u]
    d = (da, da + dw - 1)
    if inside: room(fr, u0, u1, depth, shop, d); KEEP.append([shop, *pt(fr, u1 - 1 if shop not in ("diner", "bar", "noodle", "pizza", "coffee", "bakery") else m, depth // 2 if shop not in ("diner", "bar", "noodle", "pizza", "coffee", "bakery") else depth - 1), fr.dir["left"] if shop not in ("diner", "bar", "noodle", "pizza", "coffee", "bakery") else fr.f])
    else: fr.fill(u0 + 1, y, 1, u1 - 1, y + 3, 1, "hh:w_soot")
    name = f"{shop}{sum(k.startswith(shop) for k in PLACES)}"; PLACES[name] = pt(fr, da, 2 if inside else -1); NODES[name + "_door"] = pt(fr, da, -1); inside and NODES.__setitem__(name, pt(fr, da, 2)); inside and LINKS.append((name + "_door", name)); return da
def room(fr, u0, u1, V, k, door):
    y = G + 1; a, b, c = u0 + 1, u1 - 1, V; n = b - a + 1; S = lambda u, h, v, q: fr.set(u, y + h, v, q)
    flo = {"deli": ("white_concrete", "light_gray_concrete"), "diner": ("white_concrete", "red_concrete"), "pizza": ("white_concrete", "red_concrete"), "barber": ("white_concrete", "black_concrete"), "pharm": ("white_concrete",) * 2, "suds": ("hh:clinic_tile",) * 2, "halcyon": ("hh:clinic_tile",) * 2}.get(k, ("spruce_planks",) * 2)
    fr.fill(a, y, 1, b, y + 3, c, AIR); fr.fill(u0, y, c + 1, u1, y + 4, c + 1, "hh:w_cream" if k not in ("bar", "music") else "hh:w_soot"); fr.fill(u0, y, 1, u0, y + 4, c, "hh:w_cream"); fr.fill(u1, y, 1, u1, y + 4, c, "hh:w_cream"); fr.fill(a, y + 4, 1, b, y + 4, c, "smooth_stone")
    for u in range(a, b + 1):
        for v in range(0, c + 1): fr.set(u, G, v, flo[(u + v) % 2])
    [S(u, 4, v, "sea_lantern") for u in range(a + 1, b, 4) for v in range(2, c, 4)]; cu = b - 2; ST = lambda up: fr.stair("oak", up)
    if k in ("deli", "pharm", "tools", "music", "books", "flower"):
        sh = {"deli": fr.H("deli_shelf", "right"), "pharm": fr.H("deli_shelf", "right"), "tools": "barrel[facing_direction=1,open_bit=false]", "music": "jukebox", "books": "bookshelf", "flower": "hh:lichen"}[k]; [S(a, h, v, sh) for v in range(2, c) for h in (0, 1)]; [S(u, h, c, fr.H("deli_fridge") if k == "deli" else sh) for u in range(a + 1, b) for h in (0, 1)]
        if n > 8: [S(a + 3, h, v, fr.H("deli_shelf", "right") if k in ("deli", "pharm") else sh) for v in range(4, c - 1) for h in (0, 1)]
        [S(cu, 0, v, "hh:boards") for v in range(3, c - 1)]; [S(cu, 1, v, slab("smooth_stone")) for v in range(3, c - 1)]; S(cu, 1, 4, "heavy_core"); k == "flower" and [S(u, 0, 1, fr.H("planter")) for u in range(a, b + 1) if u not in door and u - 1 not in door]
    elif k == "suds": [S(a, h, v, fr.H("washer", "right")) for v in range(2, c) for h in (0, 1)]; [S(b, h, v, fr.H("washer", "left")) for v in range(2, c) for h in (0, 1)]; [S(u, 0, 5, ST("back")) for u in range(a + 3, b - 2)]
    elif k in ("diner", "bar", "noodle", "pizza", "coffee", "bakery"):
        top = "dark_oak" if k == "bar" else "smooth_stone"; [S(u, 0, c - 3, "hh:halcyon_brass" if k in ("diner", "bar") else "hh:boards") for u in range(a + 1, b + 1)]; [S(u, 1, c - 3, slab(top)) for u in range(a + 1, b + 1)]; [S(u, h, c, "hh:halcyon_tile" if h != 1 else fr.H("rack")) for u in range(a, b + 1) for h in (0, 1, 2)]; S(b, 0, c - 1, "smoker[minecraft:cardinal_direction=north]"); S(a + 2, 1, c - 3, "heavy_core")
        for v in (2, 5): S(a, 0, v, ST("front")); S(a, 0, v + 1, slab("spruce", True)); S(b, 0, v, ST("front")); S(b, 0, v + 1, slab("spruce", True))
    elif k == "barber": [(S(a + 1, 0, v, ST("left")), S(a, 1, v, "glass_pane"), S(b - 1, 0, v, ST("right")), S(b, 1, v, "glass_pane")) for v in (3, 5, 7)]
def entry(fr, u, wall, stoop=0):
    """Street door to the flats upstairs, with a stoop on row houses."""
    y = G + 1 + stoop; fr.fill(u, y, 0, u, y, 0, "hh:door_b"); fr.set(u, y + 1, 0, "hh:door_t"); fr.set(u, y + 2, 0, f"hh:st_{wall}")
    for i in range(stoop): fr.set(u, G + 1 + i, -stoop + i, fr.stair("brick" if wall == "red" else "nether_brick")); i and fr.fill(u, G + 1, -stoop + i, u, G + i, -stoop + i, f"hh:w_{wall}")

# ---- buildings ------------------------------------------------------------------------------------------------------
def building(g, x0, z0, x1, z1, faces, floors, wall, shops=(), cor="brown", frame="w", pat=2, fe=None, seed="", tank=None, trim="black", band=0, depth=10, inside=True, stoop=False, neon=False):
    """faces: street sides, main one first. Other sides are party walls with a few rear windows."""
    r = rng(("bld", x0, z0, seed)); y0 = G + 1; yt = y0 + GH + floors * FH; g.fill(x0, G - 1, z0, x1, G - 1, z1, "stone"); g.fill(x0, G, z0, x1, G, z1, "smooth_stone"); g.fill(x0 + 1, y0, z0 + 1, x1 - 1, yt, z1 - 1, AIR); g.walls(x0, y0, z0, x1, yt, z1, f"hh:w_{wall}")
    for f in "nsew":
        fr = F(g, x0, z0, x1, z1, f)
        if f in faces: upper(fr, 0, fr.U - 1, y0 + GH, floors, wall, frame, pat, r, band=band); fr.fill(0, y0 + GH - 1, 0, fr.U - 1, y0 + GH - 1, 0, f"hh:st_{wall}")
        else:
            for u in range(3, fr.U - 3, 5):
                for q in range(floors):
                    if r.random() < .5: k = "ldcb"[int(r.integers(4))]; b = y0 + GH + q * FH; fr.set(u, b, 0, f"hh:si_{wall}"); fr.set(u, b + 1, 0, f"hh:win{frame}_{k}b"); fr.set(u, b + 2, 0, f"hh:win{frame}_{k}t"); fr.set(u, b + 3, 0, f"hh:li_{wall}")
    roof(g, x0, z0, x1, z1, yt - 1, r, tank if tank is not None else r.random() < .6); shops = list(shops)
    for f in faces:
        fr = F(g, x0, z0, x1, z1, f); crown(fr, 0, fr.U - 1, yt, wall, cor)
    for f in set("nsew") - set(faces): fr = F(g, x0, z0, x1, z1, f); fr.fill(0, yt, 0, fr.U - 1, yt, 0, f"hh:st_{wall}")
    fr = F(g, x0, z0, x1, z1, faces[0]); feu = None
    if fe is not None: feu = max(1, fr.U - 8 if fe else 1); escape(fr, feu, y0 + GH, floors, yt)
    if stoop:
        [entry(fr, u, wall, 2) for u in (2, 3)]
        for u in range(5, fr.U - 1, 2): k = "ldc"[int(r.integers(3))]; fr.set(u, y0 + 1, 0, f"hh:si_{wall}"); fr.set(u, y0 + 2, 0, f"hh:win{frame}_{k}b"); fr.set(u, y0 + 3, 0, f"hh:win{frame}_{k}t"); fr.set(u, y0 + 4, 0, f"hh:li_{wall}")
        [fr.set(u, y0, -1, fr.H("planter")) for u in range(5, fr.U - 1, 3)]
    for f in faces:
        fr = F(g, x0, z0, x1, z1, f); lead = f == faces[0]
        if shops and lead:
            e = 3 if fr.U > 12 else 0; w = (fr.U - e) // len(shops); u = 0
            if e: entry(fr, fr.U - 2, wall)
            for s in shops: front(fr, u, u + w - 1, s, wall, trim, min(depth, fr.V - 3), inside, ladder_u=feu + 1 if feu is not None else None); u += w
        elif shops:      # side street face of a corner shop: tall display windows
            near = fr.dir["left"] == faces[0]; n = min(fr.U - 1, 11); a = 0 if near else fr.U - n; TR = {"black": "hh:w_soot", "green": "hh:shed", "brass": "hh:halcyon_brass", "stone": f"hh:st_{wall}"}[trim]; k = shops[0] if near else shops[-1]; aw = SHOPS[k][3]
            fr.fill(a, y0, 0, a + n - 1, y0 + 4, 0, TR); fr.fill(a + 1, y0, 0, a + n - 2, y0, 0, f"hh:st_{wall}"); [fr.fill(u, y0 + 1, 0, u + 3, y0 + 2, 0, "hh:glazing") for u in (a + 1, a + 6) if u + 3 < a + n]; [fr.set(a + (n - 3) // 2 + i, y0 + 4, 0, fr.H(f"sg_{k}_{i}")) for i in range(3)]; aw and [fr.set(u, y0 + 3, -1, fr.H("awn_" + aw)) for u in range(a, a + n)]
            b, c = (n + 1, fr.U - 2) if near else (1, fr.U - n - 2)
            for u in range(b, c - 1, 5): q = r.random(); q < .35 and fr.fill(u, y0, 0, u + 2, y0 + 2, 0, "hh:shutter_tag" if q < .15 else "hh:shutter"); .35 < q < .6 and entry(fr, u + 1, wall); q > .6 and [(fr.set(u + d, y0 + 1, 0, f"hh:si_{wall}"), fr.set(u + d, y0 + 2, 0, f"hh:win{frame}_db"), fr.set(u + d, y0 + 3, 0, f"hh:win{frame}_dt"), fr.set(u + d, y0 + 4, 0, f"hh:li_{wall}")) for d in (0, 2)]
        elif stoop and not lead:
            for u in range(2, fr.U - 2, 4): k = "ldc"[int(r.integers(3))]; fr.set(u, y0 + 1, 0, f"hh:si_{wall}"); fr.set(u, y0 + 2, 0, f"hh:win{frame}_{k}b"); fr.set(u, y0 + 3, 0, f"hh:win{frame}_{k}t"); fr.set(u, y0 + 4, 0, f"hh:li_{wall}")
        elif not stoop:
            m = fr.U // 2; [entry(fr, u, wall) for u in (m, m + 1)]; [fr.set(u, y0 + 3, -1, fr.H("awn_green")) for u in (m, m + 1)]
            for u in range(2, fr.U - 2, 2):
                if abs(u - m) > 2: k = "ldcb"[int(r.integers(4))]; fr.set(u, y0 + 1, 0, f"hh:si_{wall}"); fr.set(u, y0 + 2, 0, f"hh:win{frame}_{k}b"); fr.set(u, y0 + 3, 0, f"hh:win{frame}_{k}t"); fr.set(u, y0 + 4, 0, f"hh:li_{wall}")
        if neon and floors > 2:
            for u in ((0, fr.U - 1) if fr.U > 14 else (int(r.choice([0, fr.U - 1])),)):
                nb = "neon" + str(r.choice(["", "_b", "_g", "_y"])); [fr.set(u, y, -1, fr.H(nb)) for y in range(y0 + GH, y0 + GH + min(floors * FH - 1, 6 + int(r.integers(0, 7))))]
        for q in range(floors):                                             # window air conditioners
            for u in range(1, fr.U - 1):
                if r.random() < .05 and "win" in (fr.get(u, y0 + GH + q * FH + 1, 0) or "") and (fr.get(u, y0 + GH + q * FH + 1, -1) in (None, AIR)): fr.set(u, y0 + GH + q * FH + 1, -1, fr.H("ac"))
    return yt
def glass_tower(g, x0, z0, x1, z1, h, c="blue", steps=(), seed=""):
    """Curtain-wall office tower with set-backs, a double-height lobby and a mechanical crown."""
    r = rng(("tower", x0, z0, seed)); y = G + 1; g.fill(x0, G, z0, x1, G, z1, "hh:paver"); lv = [(y, x0, z0, x1, z1)] + [(y + a, x0 + b, z0 + b, x1 - b, z1 - b) for a, b in steps]
    for i, (yb, a, b, c_, d) in enumerate(lv):
        ye = lv[i + 1][0] if i + 1 < len(lv) else y + h; g.fill(a + 1, yb, b + 1, c_ - 1, ye, d - 1, AIR)
        for f in "nsew":
            fr = F(g, a, b, c_, d, f)
            for yy in range(yb, ye):
                k = (yy - y) % 4
                if k == 3: fr.fill(0, yy, 0, fr.U - 1, yy, 0, f"hh:cw_{c}_s")
                else:
                    if k == 0: lit = r.random(fr.U // 4 + 1) < .26
                    [fr.set(u, yy, 0, f"hh:cw_{c}_{'l' if lit[u // 4] else 'v'}") for u in range(fr.U)]
        for x in (a, c_):
            for z in (b, d): g.fill(x, yb, z, x, ye, z, "smooth_stone")
        g.fill(a, ye, b, c_, ye, d, "hh:roof_silver"); g.walls(a, ye + 1, b, c_, ye + 1, d, f"hh:cw_{c}_s")
    a, b, c_, d = lv[-1][1:]; ye = y + h; g.fill(a + 4, ye + 1, b + 4, c_ - 4, ye + 5, d - 4, "hh:grating"); g.fill(a + 5, ye + 6, b + 5, a + 5, ye + 14, b + 5, "iron_bars"); lobby(g, x0, z0, x1, z1); return ye
def lobby(g, x0, z0, x1, z1, brass=False):
    y = G + 1; P = "hh:halcyon_brass" if brass else "smooth_stone"; g.fill(x0 + 1, y, z0 + 1, x1 - 1, y + 5, z1 - 1, AIR); g.fill(x0 + 1, y + 6, z0 + 1, x1 - 1, y + 6, z1 - 1, "smooth_stone")
    for f in "nsew":
        fr = F(g, x0, z0, x1, z1, f); fr.fill(0, y, 0, fr.U - 1, y + 5, 0, "hh:glazing"); [fr.fill(u, y, 0, u, y + 5, 0, P) for u in (0, *range(5, fr.U - 4, 5), fr.U - 1)]; fr.fill(0, y + 6, 0, fr.U - 1, y + 6, 0, P); m = fr.U // 2; fr.fill(m - 1, y, 0, m + 1, y + 2, 0, AIR); fr.fill(m - 3, y + 4, -1, m + 3, y + 4, -1, slab("smooth_stone"))
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2; g.fill(cx - 4, y, cz - 3, cx + 4, y + 5, cz + 3, "hh:st_lime"); [g.fill(cx + s, y, cz + t, cx + s + 1, y + 2, cz + t, "iron_block") for s in (-3, 2) for t in (-3, 3)]; [g.set(x, y + 6, z, "sea_lantern") for x in range(x0 + 3, x1 - 1, 5) for z in range(z0 + 3, z1 - 1, 5)]
def deco_tower(g, x0, z0, x1, z1, h, steps, wall="lime", spire=True, brass=True):
    """Stone piers running the full height, dark spandrels between them, stepped shoulders and a lit crown."""
    r = rng(("deco", x0, z0)); y = G + 1; lv = [(y, x0, z0, x1, z1)] + [(y + a, x0 + b, z0 + b, x1 - b, z1 - b) for a, b in steps]; g.fill(x0, G, z0, x1, G, z1, "hh:paver"); W_ = f"hh:w_{wall}"
    for i, (yb, a, b, c, d) in enumerate(lv):
        ye = lv[i + 1][0] if i + 1 < len(lv) else y + h; g.fill(a + 1, yb, b + 1, c - 1, ye, d - 1, AIR)
        for f in "nsew":
            fr = F(g, a, b, c, d, f); fr.fill(0, yb, 0, fr.U - 1, ye, 0, W_); off = 2 + ((fr.U - 5) % 3) // 2
            for u in range(off, fr.U - 2):
                if (u - off) % 3 == 2: continue
                for yy in range(yb, ye - 1):
                    k = (yy - y) % 4
                    if k in (0, 3): fr.set(u, yy, 0, "hh:deco")
                    elif k == 1: q = "ldddcl"[int(r.integers(6))]; fr.set(u, yy, 0, f"hh:wink_{q}b"); fr.set(u, yy + 1, 0, f"hh:wink_{q}t")
            fr.fill(0, ye - 1, 0, fr.U - 1, ye - 1, 0, f"hh:st_{wall}")
            for u in range(1, fr.U, 3): fr.set(u, ye + 1, 0, f"hh:st_{wall}"); fr.set(u, ye + 2, 0, "hh:halcyon_brass" if brass else W_)
        g.fill(a + 1, ye, b + 1, c - 1, ye, d - 1, "hh:roof_silver")
    a, b, c, d = lv[-1][1:]; ye = y + h; k = 3
    while spire and c - a > 2 * k + 2: g.walls(a + k, ye + 1 + (k - 3) * 2, b + k, c - k, ye + 4 + (k - 3) * 2, d - k, "hh:halcyon_brass" if k % 2 else "hh:halcyon_tile"); g.fill(a + k, ye + 4 + (k - 3) * 2, b + k, c - k, ye + 4 + (k - 3) * 2, d - k, "sea_lantern" if k == 4 else "hh:halcyon_brass"); k += 1
    if spire: cx, cz = (a + c) // 2, (b + d) // 2; t = ye + 4 + (k - 4) * 2; g.fill(cx, t, cz, cx, min(HT - 2, t + 14), cz, "iron_block"); g.fill(cx, min(HT - 1, t + 15), cz, cx, min(HT - 1, t + 15), cz, "redstone_lamp")
    lobby(g, x0, z0, x1, z1, brass); return ye
def board(fr, u, y, v, n):
    """A lit four by three billboard on a steel frame."""
    for i in range(4):
        for j in range(3): fr.set(u + i, y + 2 - j, v, f"hh:bb_{n}_{i}{j}")
    K = "black_concrete"; [fr.fill(u - 1, q, v, u + 4, q, v, K) for q in (y - 1, y + 3)]; [fr.fill(q, y, v, q, y + 2, v, K) for q in (u - 1, u + 4)]

# ---- roads ----------------------------------------------------------------------------------------------------------
def roads(g):
    W, _, D = g.size
    r = rng("roads"); g.fill(0, G - 2, 0, W - 1, G - 1, D - 1, "stone"); g.fill(0, G, 0, W - 1, G, D - 1, "hh:sidewalk"); sw = np.argwhere(r.random((W, D)) < .12); k = g.id("hh:sidewalk2"); g.a[sw[:, 0], G, sw[:, 1]] = k
    for i, ax in enumerate(AVE):
        g.fill(ax + 4, G, 0, ax + 19, G, D - 1, "hh:asphalt"); g.fill(ax + 3, G, 0, ax + 3, G, D - 1, "hh:curb"); g.fill(ax + 20, G, 0, ax + 20, G, D - 1, "hh:curb"); g.fill(ax + 11, G, 0, ax + 11, G, D - 1, "hh:yellow_z")
        for x in (8, 15): [g.set(ax + x, G, z, "hh:dash_z") for z in range(0, D) if z % 3 == 0]
        for x in (5, 18): g.fill(ax + x, G, 0, ax + x, G, D - 1, "hh:edge_z")
    for j, sz in enumerate(STR):
        for z, b in ((3, "hh:asphalt"),): g.fill(0, G, sz + 3, W - 1, G, sz + 12, b)
        for z in (2, 13): g.fill(0, G, sz + z, W - 1, G, sz + z, "hh:curb")
        for z in (4, 11): g.fill(0, G, sz + z, W - 1, G, sz + z, "hh:edge_x")
    for ax in AVE:
        for sz in STR:
            g.fill(ax, G, sz, ax + 23, G, sz + 15, "hh:asphalt")
            for a, b in ((0, 3), (20, 23)):
                g.fill(ax + a, G, sz + 3, ax + b, G, sz + 12, "hh:zebra_x")
                for c, d in ((0, 2), (13, 15)): g.fill(ax + a, G, sz + c, ax + b, G, sz + d, "hh:sidewalk")
            for c, d in ((0, 2), (13, 15)): g.fill(ax + 4, G, sz + c, ax + 19, G, sz + d, "hh:zebra_z")
            sz > 0 and g.fill(ax + 6, G, sz - 2, ax + 10, G, sz - 2, "hh:stop_x"); sz + 17 < D and g.fill(ax + 12, G, sz + 17, ax + 17, G, sz + 17, "hh:stop_x"); g.set(ax + 9, G, sz + 7, "hh:manhole")
    if D == 76: g.fill(6, G, D - 2, 10, G, D - 2, "hh:stop_x")          # a lone tile also carries the next crossing's stop line
    for _ in range(max(8, W * D // 1365)):
        x, z = int(r.integers(W)), int(r.integers(D))
        if g.get(x, G, z) == "hh:asphalt": g.set(x, G, z, "hh:manhole" if r.random() < .3 else "hh:asphalt2")
TREE = "oak"
def leaf(g, x, y, z, b): 0 <= x < g.size[0] and 0 <= z < g.size[2] and g.get(x, y, z) in (None, AIR) and g.set(x, y, z, b)
def tree(g, x, z, r, tall=0):
    if TREE == "palm":
        h = 7 + int(r.integers(0, 4)); g.set(x, G, z, "sand"); g.fill(x, G + 1, z, x, G + h, z, log("jungle_log")); L = "jungle_leaves[persistent_bit=true,update_bit=false]"; leaf(g, x, G + h + 1, z, L)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            for k, y in ((1, 1), (2, 1), (3, 0)) if dx * dz == 0 else ((1, 1), (2, 0)): leaf(g, x + dx * k, G + h + y, z + dz * k, L)
        return
    if TREE == "spruce":
        h = 8 + int(r.integers(0, 4)); g.set(x, G, z, "grass_block"); g.fill(x, G + 1, z, x, G + h, z, log("spruce_log")); L = "spruce_leaves[persistent_bit=true,update_bit=false]"
        for y in range(3, h + 2):
            q = .4 + (h + 1 - y) * .32 + (.7 if (h - y) % 2 else 0)
            for dx in range(-3, 4):
                for dz in range(-3, 4): math.hypot(dx, dz) <= min(3, q) and leaf(g, x + dx, G + y, z + dz, L)
        return
    WD, LF = ("cherry_log", "cherry_leaves[persistent_bit=true,update_bit=false]") if TREE == "cherry" else ("oak_log", LEAF)
    g.set(x, G, z, "grass_block"); h = 5 + int(r.integers(0, 3)) + tall; g.fill(x, G + 1, z, x, G + h, z, log(WD))
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            for dy in range(h - 1, h + 4):
                d = math.hypot(dx, dz) + abs(dy - h - .6) * .75
                if d < 3 and r.random() < .93 and 0 <= x + dx < g.size[0] and 0 <= z + dz < g.size[2] and g.get(x + dx, G + dy, z + dz) in (None, AIR): g.set(x + dx, G + dy, z + dz, LF)
H = lambda n, d: f"hh:{n}[minecraft:cardinal_direction={CARD[d]}]"
def lamp(g, x, z, d):
    g.set(x, G + 1, z, H("pole_base", d)); [g.set(x, y, z, H("pole", d)) for y in range(G + 2, G + 7)]; g.set(x, G + 7, z, H("cobra", d))
PAR = 0
def signals(g):
    """Mast arms over every crossing: two for the avenue, one for the one-way street, with street names on the pole."""
    out = []
    for i, ax in enumerate(AVE):
        for j, sz in enumerate(STR):
            for x, z, d, step in ((ax + 3, sz + 13, "n", 1), (ax + 20, sz + 2, "s", -1)):          # facing avenue traffic
                g.set(x, G + 1, z, H("pole_base", d)); [g.set(x, y, z, H("pole", d)) for y in range(G + 2, G + 7)]; g.set(x, G + 7, z, H("mast_end" if (d == "n") == (step < 0) else "mast_end_l", d))
                for k in range(1, 6): g.set(x + k * step, G + 7, z, H("signal_g" if k == 5 else "mast", d))
                out.append([x + 5 * step, G + 7, z, "a"]); g.set(x, G + 5, z, H("st_" + ANAME[i % 4], "e")); g.set(x, G + 4, z, H("st_" + SNAME[j % 5], d))
            e = (j + PAR) % 2 == 0; x, z = (ax + 21, sz + 13) if e else (ax + 2, sz + 2); d = "w" if e else "e"; step = -1 if e else 1                                    # facing street traffic
            g.set(x, G + 1, z, H("pole_base", d)); [g.set(x, y, z, H("pole", d)) for y in range(G + 2, G + 7)]; g.set(x, G + 7, z, H("mast_end" if e else "mast_end", d)); g.set(x, G + 4, z, H("oneway", "n" if e else "s"))
            for k in range(1, 5): g.set(x, G + 7, z + k * step, H("signal_r" if k == 4 else "mast", d))
            out.append([x, G + 7, z + 4 * step, "s"])
    return out
SEED = 0
def furnish(g):
    """Lamps, trees and kerb clutter. Nothing stands on the walking line, one block in from the buildings."""
    r = rng(("furnish", SEED))
    def put(x, z, b, y=G + 1):
        if g.get(x, y, z) in (None, AIR) and "sidewalk" in (g.get(x, G, z) or "") + ("sidewalk" if g.get(x, G, z) == "hh:curb" else ""): g.set(x, y, z, b); return True
    for sz in STR:
        for c in COL:
            for x in range(c + 6, c + 92, 8):
                for z, d in ((sz + 2, "s"), (sz + 13, "n")):
                    q = r.random(); k = (x - c) // 8
                    if k % 3 == 0: lamp(g, x, z, d)
                    elif q < .42: tree(g, x, z, r)
                    elif q < .52: put(x, z, H("hydrant", d))
                    elif q < .64: put(x, z, H("bin", d))
                    elif q < .72: put(x, z, H("mailbox", "s" if d == "n" else "n"))
                    elif q < .82: [put(x + i, z, H("bags", d)) for i in (0, 1)]
                    elif q < .9: [put(x + i, z, H("newsbox", "s" if d == "n" else "n")) for i in (0, 1)]
    for ax in AVE:
        for b in ROW:
            for z in range(b + 5, b + 56, 8):
                for x, d in ((ax + 3, "e"), (ax + 20, "w")):
                    q = r.random(); k = (z - b) // 8
                    if k % 3 == 0: lamp(g, x, z, d)
                    elif q < .4: tree(g, x, z, r)
                    elif q < .5: put(x, z, H("hydrant", d))
                    elif q < .62: put(x, z, H("bin", d))
                    elif q < .7: [put(x, z + i, H("bags", d)) for i in (0, 1)]
                    elif q < .8: put(x, z, H("mailbox", "w" if d == "e" else "e"))
    if len(AVE) < 3: return
    for x, z in ((AVE[1] + 9, STR[1] + 28), (AVE[2] + 14, STR[3] + 30), (AVE[1] + 14, STR[2] + 40)): g.set(x, G + 1, z, H("steam_pipe", "n")); g.set(x, G + 2, z, H("steam_pipe", "n")); g.set(x, G + 3, z, H("steam_top", "n")); SPOTS.append(["steam", x + .5, G + 3.7, z + .5])
    for x, z in ((COL[0] + 30, STR[2] + 2), (COL[1] + 30, STR[1] + 13), (COL[2] + 60, STR[3] + 2)): g.set(x, G + 1, z, H("cart", "s" if z % 76 < 8 else "n")); g.set(x + 1, G + 1, z, H("lamp_post", "n")); g.set(x + 1, G + 2, z, H("lamp_post", "n")); g.set(x + 1, G + 3, z, H("umbrella", "n"))

# ---- the twelve blocks ----------------------------------------------------------------------------------------------
RESI = [("red", "brown", "w"), ("tan", "copper", "k"), ("brown", "black", "w"), ("cream", "cream", "k"), ("red", "copper", "w"), ("soot", "black", "w"), ("white", "cream", "k"), ("brownstone", "brown", "w")]
POOL = ["pizza", "books", "barber", "flower", "tools", "music", "noodle", "coffee", "bakery", "pharm", "bar", "diner"]
def city_block(g, bx, bz, lo, hi, seed, shops=True, wide=(12, 13, 16), ends=True, skip=(), furnished=3):
    """Avenue-end corners plus two rows of row buildings with a yard between them."""
    r = rng(("cb", seed)); q = list(POOL); r.shuffle(q); used = 0
    def pick():
        nonlocal used
        used += 1; return q[used % len(q)]
    def one(x0, z0, x1, z1, faces, **k):
        if any(x0 <= b and a <= x1 and z0 <= d and c <= z1 for a, c, b, d in skip): return
        w, c, fr = RESI[int(r.integers(len(RESI)))]; n = (x1 - x0 if faces[0] in "ns" else z1 - z0) + 1; s = [pick() for _ in range(2 if n >= 19 else 1)] if shops else (); building(g, x0, z0, x1, z1, faces, int(r.integers(lo, hi + 1)), w, s, c, fr, int(r.choice([2, 2, 3])), fe=int(r.integers(2)) if hi < 9 and n >= 10 else None, trim=str(r.choice(["black", "green", "stone"])), band=int(r.choice([0, 0, 3])), seed=seed, **k)
    if ends:
        for f, x0, x1 in (("w", bx, bx + 21), ("e", bx + 74, bx + 95)): one(x0, bz, x1, bz + 19, f + "n"); one(x0, bz + 20, x1, bz + 39, f); one(x0, bz + 40, x1, bz + 59, f + "s")
    for f, z0, z1 in (("n", bz, bz + 23), ("s", bz + 36, bz + 59)):
        x = bx + 22 if ends else bx; end = bx + 73 if ends else bx + 95
        while x <= end:
            w = int(r.choice(wide)); w = end - x + 1 if end - x + 1 - w < 9 else w; one(x, z0, x + w - 1, z1, f); x += w
    g.fill(bx + 22, G, bz + 24, bx + 73, G, bz + 35, "hh:paver")
def blocks(g):
    C, R = COL, ROW
    # --- midtown row: towers and plazas
    x, z = C[0], R[0]; glass_tower(g, x + 2, z + 4, x + 31, z + 33, 118, "blue", ((70, 3), (98, 6))); deco_tower(g, x + 38, z + 24, x + 65, z + 55, 92, ((46, 3), (72, 6)), "tan", spire=False, brass=False); glass_tower(g, x + 70, z + 4, x + 93, z + 40, 78, "bronze", ((60, 4),)); plaza(g, x + 36, z + 2, x + 66, z + 20); building(g, x + 2, z + 38, x + 31, z + 59, "sw", 10, "lime", ("bank",), "cream", "k", 3, inside=False); building(g, x + 70, z + 44, x + 95, z + 59, "se", 7, "white", ("coffee", "books"), "cream", "k")
    x, z = C[1], R[0]; halcyon(g, x, z)
    x, z = C[2], R[0]; glass_tower(g, x + 2, z + 26, x + 33, z + 57, 104, "green", ((64, 4),)); glass_tower(g, x + 62, z + 4, x + 93, z + 33, 90, "blue", ((48, 3), (76, 7))); building(g, x + 2, z, x + 27, z + 21, "nw", 12, "cream", ("diner", "coffee"), "copper", "k", 3, tank=True); deco_tower(g, x + 36, z + 2, x + 57, z + 25, 70, ((44, 3),), "slate", spire=False, brass=False); building(g, x + 38, z + 32, x + 58, z + 59, "s", 9, "tan", ("noodle", "pharm"), "brown", "w"); building(g, x + 64, z + 38, x + 95, z + 59, "se", 11, "red", ("bakery", "music", "books"), "cream", "w", tank=True)
    # --- second row: pre-war flats, the square, offices
    city_block(g, C[0], R[1], 8, 13, "prewar", wide=(16, 18, 18))
    square(g, C[1], R[1]); city_block(g, C[2], R[1], 6, 10, "cast", wide=(13, 16, 18))
    # --- third row: the old tenement streets either side of the park
    x, z = C[0], R[2]; city_block(g, x, z, 4, 6, "orchard", wide=(12, 12, 13), skip=((x + 74, z + 40, x + 95, z + 59),)); building(g, x + 74, z + 40, x + 95, z + 59, "se", 5, "red", ("deli",), "brown", "w", 2, fe=1, depth=12)
    park(g, C[1], R[2])
    x, z = C[2], R[2]; city_block(g, x, z, 4, 6, "canal", wide=(12, 13, 13), skip=((x + 22, z + 36, x + 73, z + 59), (x, z + 20, x + 21, z + 39))); building(g, x, z + 20, x + 21, z + 39, "w", 5, "cream", ("suds",), "copper", "w", 2, fe=0, depth=12); engine_house(g, x + 22, z + 36, x + 43, z + 59); building(g, x + 44, z + 36, x + 57, z + 59, "s", 5, "brown", ("bar",), "black", "w", fe=1); building(g, x + 58, z + 36, x + 73, z + 59, "s", 4, "tan", ("barber",), "copper", "k", fe=0)
    # --- fourth row: row houses, hospital and precinct, the waterfront works with Unit 9
    x, z = C[0], R[3]
    for f, a, b in (("n", z, z + 17), ("s", z + 42, z + 59)):
        for i in range(12): wl, c, fr_ = [("brownstone", "brown", "k"), ("red", "black", "w"), ("brownstone", "black", "w"), ("tan", "brown", "k")][(i * 5 + (f == "s")) % 4]; q = a + (3 if f == "n" else 0); w = b - (0 if f == "n" else 3); building(g, x + i * 8, q, x + i * 8 + 7, w, f + ("w" if i == 0 else "e" if i == 11 else ""), 2 + (i % 3 == 1), wl, (), c, fr_, 2, tank=False, stoop=True)
    g.fill(x, G, z + 18, x + 95, G, z + 41, "grass_block"); [tree(g, x + 5 + i * 9, z + 24 + (i % 2) * 11, rng(("yd", i))) for i in range(10)]; g.fill(x, G + 1, z + 29, x + 95, G + 1, z + 29, "spruce_fence")
    hospital(g, C[1], R[3]); works(g, C[2], R[3])
def plaza(g, x0, z0, x1, z1):
    g.fill(x0, G, z0, x1, G, z1, "hh:paver"); r = rng(("pz", x0))
    for x in range(x0 + 3, x1 - 2, 6): tree(g, x, z0 + 3, r); g.set(x + 2, G + 1, z0 + 4, H("seat", "s")); g.set(x + 3, G + 1, z0 + 4, H("seat", "s"))
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2 + 3; fountain(g, cx, cz, 4)
def fountain(g, cx, cz, r):
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            d = math.hypot(x, z)
            if d < r + .4: g.set(cx + x, G, cz + z, "hh:st_lime"); g.set(cx + x, G + 1, cz + z, "hh:st_lime" if d > r - .7 else "water[liquid_depth=0]")
    g.fill(cx, G + 1, cz, cx, G + 3, cz, "hh:st_lime"); g.set(cx, G + 4, cz, "sea_lantern"); SPOTS.append(["fountain", cx + .5, G + 5, cz + .5])
def halcyon(g, x, z):
    """Halcyon headquarters: the tallest tower in the city, with its Glasshouse laboratory on the forecourt."""
    g.fill(x, G, z, x + 95, G, z + 59, "hh:paver"); deco_tower(g, x + 28, z + 10, x + 67, z + 49, 122, ((30, 4), (66, 8), (98, 12)), "lime"); fr = F(g, x + 28, z + 10, x + 67, z + 49, "s"); [fr.set(18 + i, G + 7, -1, fr.H(f"sg_halcyon_{i}")) for i in range(3)]; NODES["halcyon"] = pt(fr, 20, 3); NODES["halcyon_door"] = pt(fr, 20, -2); LINKS.append(("halcyon_door", "halcyon")); PLACES["halcyon0"] = pt(fr, 20, 3)
    fr = F(g, x + 28, z + 10, x + 67, z + 49, "s"); fr.fill(15, G + 1, 7, 25, G + 1, 7, "hh:halcyon_brass"); fr.fill(15, G + 2, 7, 25, G + 2, 7, slab("smooth_stone")); [fr.set(u, G + 1, 4, fr.H("planter")) for u in (4, 8, 31, 35)]
    glasshouse(g, x + 72, z + 14, x + 93, z + 45); r = rng("hc"); [tree(g, x + 5 + (i % 3) * 8, z + 8 + i * 7, r) for i in range(7)]; fountain(g, x + 13, z + 52, 3); [g.set(x + 8 + i * 5, G + 1, z + 57, H("planter", "s")) for i in range(17)]
def glasshouse(g, x0, z0, x1, z1):
    B = "hh:halcyon_brass"; R = G; g.fill(x0, R, z0, x1, R, z1, "hh:clinic_tile"); g.fill(x0 + 1, R + 1, z0 + 1, x1 - 1, R + 16, z1 - 1, AIR); g.walls(x0, R + 1, z0, x1, R + 5, z1, "hh:glazing"); g.walls(x0, R + 1, z0, x1, R + 1, z1, "hh:halcyon_tile"); g.walls(x0, R + 6, z0, x1, R + 6, z1, B); w = (x1 - x0) // 2
    for z in range(z0, z1 + 1):
        rib = (z - z0) % 5 == 0 or z == z1
        for i in range(w + 1): b = B if rib or i == w else "hh:glazing"; g.set(x0 + i, R + 7 + i * 7 // w, z, b); g.set(x1 - i, R + 7 + i * 7 // w, z, b)
        if rib: g.fill(x0, R + 1, z, x0, R + 6, z, B); g.fill(x1, R + 1, z, x1, R + 6, z, B)
        if z in (z0, z1):
            for i in range(w + 1): g.fill(x0 + i, R + 7, z, x0 + i, R + 7 + i * 7 // w, z, "hh:glazing"); g.fill(x1 - i, R + 7, z, x1 - i, R + 7 + i * 7 // w, z, "hh:glazing")
    m = (z0 + z1) // 2; g.fill(x0, R + 1, m - 1, x0, R + 3, m + 1, AIR); g.fill(x0 + 1, R, m - 1, x1 - 1, R, m + 1, "hh:halcyon_tile")
    for z in range(z0 + 3, z1 - 2, 4):
        if abs(z - m) > 2: [g.set(x, R + 1, z, H("planter", "n")) for x in range(x0 + 3, x0 + 8)]; [g.set(x, R + 1, z, H("bench", "n") if x % 3 else H("centrifuge", "n")) for x in range(x1 - 7, x1 - 2)]
    for i, c in enumerate(("ochre", "pearlescent", "verdant")): q = x1 - 3 - i * 3; g.set(q, R + 1, m + 4, B); g.fill(q, R + 2, m + 4, q, R + 5, m + 4, f"{c}_froglight[pillar_axis=y]"); g.set(q, R + 6, m + 4, B)
    PLACES["glasshouse"] = (x0 + 3, G + 1, m); NODES["glasshouse_door"] = (x0 - 2, G + 1, m); g.fill(x1, G + 1, m - 1, x1, G + 3, m + 1, AIR); g.fill(x0 + 1, G + 1, m, x1 - 1, G + 1, m, AIR); NODES["glasshouse"] = (x0 + 3, G + 1, m); LINKS.append(("glasshouse_door", "glasshouse"))
def square(g, x, z):
    """Broadlight Square: hotel, theatre and stacked billboards round a stepped plaza."""
    building(g, x, z, x + 25, z + 59, "wnse", 14, "tan", ("hotel", "diner", "pizza"), "copper", "k", 2, tank=True, inside=True); building(g, x + 70, z, x + 95, z + 59, "ensw", 12, "slate", ("music", "books", "coffee"), "black", "k", 3, tank=True); g.fill(x + 26, G, z, x + 69, G, z + 59, "hh:paver")
    building(g, x + 34, z + 18, x + 61, z + 41, "sn", 6, "red", ("theatre",), "cream", "k", 3, tank=False, trim="brass"); fr = F(g, x + 34, z + 18, x + 61, z + 41, "s"); board(fr, 3, G + 11, -1, "show"); board(fr, 10, G + 11, -1, "cola"); board(fr, 17, G + 11, -1, "halcyon"); board(fr, 6, G + 18, -1, "news"); board(fr, 14, G + 18, -1, "show"); [fr.fill(u, G + 6, -3, u, G + 6, -1, "sea_lantern" if u % 2 else "hh:halcyon_brass") for u in range(6, 22)]; fr.fill(6, G + 7, -3, 21, G + 7, -1, "red_concrete"); [fr.set(u, G + 8, -3, "sea_lantern") for u in range(6, 22, 3)]
    fr = F(g, x + 34, z + 18, x + 61, z + 41, "n"); board(fr, 5, G + 10, -1, "news"); board(fr, 14, G + 10, -1, "cola"); fr = F(g, x, z, x + 25, z + 59, "e"); board(fr, 6, G + 14, -1, "cola"); board(fr, 6, G + 22, -1, "news"); board(fr, 44, G + 14, -1, "halcyon"); board(fr, 44, G + 22, -1, "show"); fr = F(g, x + 70, z, x + 95, z + 59, "w"); board(fr, 6, G + 14, -1, "halcyon"); board(fr, 6, G + 22, -1, "cola"); board(fr, 44, G + 14, -1, "show"); board(fr, 44, G + 22, -1, "news")
    r = rng("sq"); [g.set(q, G + 1, z + 50, H("seat", "n")) for q in range(x + 38, x + 58) if q % 4 < 2]; [tree(g, q, z + 8, r) for q in range(x + 32, x + 66, 8)]; fountain(g, x + 47, z + 9, 3); subway(g, x + 30, z + 48)
def subway(g, x, z):
    """Stairs down to a tiled platform with a track bed."""
    g.fill(x - 1, 1, z - 6, x + 34, G - 1, z + 9, "stone"); g.fill(x, 2, z - 5, x + 33, 6, z + 8, AIR); g.fill(x, 1, z - 5, x + 33, 1, z + 8, "hh:clinic_tile"); g.fill(x, 1, z + 4, x + 33, 1, z + 8, "gravel"); g.fill(x, 1, z + 3, x + 33, 1, z + 3, "yellow_concrete"); g.fill(x, 7, z - 6, x + 33, 7, z + 9, "hh:clinic_tile"); g.walls(x - 1, 1, z - 6, x + 34, 6, z + 9, "hh:clinic_tile"); g.walls(x - 1, 4, z - 6, x + 34, 4, z + 9, "hh:halcyon_tile")
    g.fill(x, 1, z + 4, x + 33, 1, z + 8, "gravel"); [g.fill(x, 2, q, x + 33, 2, q, "hh:steel") for q in ()]; [g.set(q, 7, z - 1, "sea_lantern") for q in range(x + 3, x + 33, 5)]
    for i in range(7): y = G - i; q = x + 1 + i; g.fill(q, y, z - 2, q, G + 3, z - 1, AIR); [g.set(q, y, k, "stone_brick_stairs[weirdo_direction=1,upside_down_bit=false]") for k in (z - 2, z - 1)]; y > 2 and g.fill(q, 1, z - 2, q, y - 1, z - 1, "stone_bricks")
    for q in range(x, x + 9): g.set(q, G + 1, z - 3, "iron_bars"); g.set(q, G + 1, z, "iron_bars")
    g.fill(x + 8, G + 1, z - 2, x + 8, G + 1, z - 1, "iron_bars"); [g.set(x, G + 2, k, H("globe", "w")) for k in (z - 3, z)]; fr = F(g, x + 3, z - 3, x + 5, z - 3, "n"); [fr.set(i, G + 2, 0, fr.H(f"sg_subway_{i}")) for i in range(3)]; [g.set(q, 2, z - 5, H("seat", "s")) for q in range(x + 12, x + 32) if q % 5 < 2]; PLACES["subway0"] = (x + 14, 2, z); NODES["subway"] = (x + 14, 2, z - 1); NODES["subway_door"] = (x - 1, G + 1, z - 1); NODES["subway_foot"] = (x + 8, 2, z - 1); LINKS.extend([("subway_door", "subway_foot"), ("subway_foot", "subway")])
def park(g, x, z):
    """Tillage Park: lawns, curving paths, a pond and a bandstand."""
    g.fill(x, G, z, x + 95, G, z + 59, "grass_block"); r = rng("park"); cx, cz = x + 48, z + 30
    for a in range(96):
        for b in range(60):
            d = math.hypot((a - 48) / 1.35, b - 30); p = abs(d - 20) < 1.6 or abs((a - 48) * .62 - (b - 30)) < 1.5 or abs((a - 48) * .62 + (b - 30)) < 1.5 or d < 6.5
            pond = math.hypot((a - 74) / 1.5, b - 30) < 6
            if a in (0, 95) or b in (0, 59): g.set(x + a, G + 1, z + b, AIR if abs(a - 48) < 3 or b in range(28, 33) or min(a, 95 - a) < 3 and min(b, 59 - b) < 3 else "iron_bars")
            if pond: g.set(x + a, G, z + b, "water[liquid_depth=0]"); g.set(x + a, G - 1, z + b, "sand")
            elif p: g.set(x + a, G, z + b, "hh:paver")
            elif r.random() < .1: g.set(x + a, G + 1, z + b, str(r.choice(["short_grass", "poppy", "dandelion", "short_grass"])))
    for _ in range(70):
        a, b = int(r.integers(4, 92)), int(r.integers(4, 56))
        if all(g.get(x + a + i, G, z + b + j) == "grass_block" for i in (-1, 0, 1) for j in (-1, 0, 1)) and all((g.get(x + a + i, G + 2, z + b + j) or "") == "" for i in range(-3, 4) for j in range(-3, 4)): tree(g, x + a, z + b, r, 1)
    for a in range(8): q = (a + .5) * math.pi / 4; p = (round(cx + 4 * math.cos(q)), round(cz + 4 * math.sin(q))); g.fill(p[0], G + 1, p[1], p[0], G + 5, p[1], "hh:st_white")
    for a in range(-5, 6):
        for b in range(-5, 6):
            d = math.hypot(a, b)
            if d < 5.4: g.set(cx + a, G, cz + b, "hh:st_lime")
            for h, q in ((6, 5.6), (7, 4.2), (8, 2.8), (9, 1.4)): d < q and g.set(cx + a, G + h, cz + b, "waxed_oxidized_cut_copper")
    for a, b, d in ((30, 12, "s"), (31, 12, "s"), (64, 12, "s"), (65, 12, "s"), (30, 47, "n"), (31, 47, "n"), (64, 47, "n"), (65, 47, "n")): g.set(x + a, G + 1, z + b, H("seat", d))
    for a, b in ((28, 22), (68, 22), (28, 38), (68, 38), (45, 6), (45, 54)): g.set(x + a, G + 1, z + b, H("lamp_base", "n")); g.set(x + a, G + 2, z + b, H("lamp_post", "n")); g.set(x + a, G + 3, z + b, H("lamp_head", "n"))
    NODES.update(park_n=(cx, G + 1, z + 2), park_c=(cx, G + 1, cz + 7), park_s=(cx, G + 1, z + 57), bandstand=(cx, G + 1, cz)); [g.fill(cx - 1, G, b, cx + 1, G, b, "hh:paver") for b in range(z, z + 60)]; LINKS.extend([("park_n", "bandstand"), ("bandstand", "park_c"), ("park_c", "park_s")]); PLACES["park"] = (cx, G + 1, cz + 7)
def engine_house(g, x0, z0, x1, z1):
    yt = building(g, x0, z0, x1, z1, "s", 2, "red", (), "cream", "w", 2, tank=False); fr = F(g, x0, z0, x1, z1, "s"); y = G + 1; fr.fill(0, y, -1, fr.U - 1, y + 4, -1, AIR); fr.fill(1, y, 0, fr.U - 2, y + 4, 0, "hh:w_red")
    for u in (3, 12): fr.fill(u - 1, y, 0, u + 6, y + 4, 0, "red_concrete"); fr.fill(u, y, 0, u + 5, y + 3, 0, AIR)
    [fr.set(9 + i, y + 5, 0, fr.H(f"sg_engine_{i}")) for i in range(3)]; fr.fill(1, y, 1, fr.U - 2, y + 4, 20, AIR); fr.fill(1, G, 1, fr.U - 2, G, 20, "smooth_stone"); fr.fill(1, y + 5, 1, fr.U - 2, y + 5, 20, "spruce_planks"); [fr.set(u, y + 5, v, "sea_lantern") for u in (5, 15) for v in (4, 10, 16)]; [fr.set(20, y + h, v, fr.H("rack", "left")) for v in range(3, 18, 2) for h in (0,)]; [fr.set(10, y, v, "barrel[facing_direction=1,open_bit=false]") for v in (12, 14)]; PLACES["engine0"] = pt(fr, 6, 4); NODES["engine_door"] = pt(fr, 6, -1); NODES["engine"] = pt(fr, 6, 4); LINKS.append(("engine_door", "engine")); SPOTS.append(["park_engine", *[v + .5 for v in pt(fr, 5, 9)], fr.f])
def hospital(g, x, z):
    """St Aurea hospital on the west half, the Ninth Precinct on the east."""
    building(g, x, z, x + 55, z + 27, "nwse", 7, "white", (), "cream", "k", 3, tank=False); fr = F(g, x, z, x + 55, z + 27, "n"); m = 28; y = G + 1; fr.fill(m - 4, y, 0, m + 5, y + 3, 0, "hh:glazing"); fr.fill(m, y, 0, m + 1, y + 2, 0, AIR); [fr.set(m - 1 + i, y + 4, 0, fr.H(f"sg_hospital_{i}")) for i in range(3)]; fr.fill(m - 5, y + 3, -2, m + 6, y + 3, -1, slab("smooth_stone")); [fr.set(u, y + 3, -1, AIR) for u in ()]
    fr.fill(2, y, 1, fr.U - 3, y + 4, 24, AIR); fr.fill(2, G, 0, fr.U - 3, G, 24, "hh:clinic_tile"); fr.fill(1, y + 5, 1, fr.U - 2, y + 5, 25, "smooth_stone"); [fr.set(u, y + 5, v, "sea_lantern") for u in range(5, 52, 6) for v in (4, 12, 20)]; fr.fill(m - 4, y, 6, m + 5, y, 6, "hh:clinic_tile"); fr.fill(m - 4, y + 1, 6, m + 5, y + 1, 6, slab("smooth_stone")); [(fr.fill(u, y, 18, u, y, 19, "white_wool"), fr.set(u, y, 20, "light_blue_wool"), fr.set(u + 1, y, 20, fr.H("drip"))) for u in range(5, 50, 6)]; PLACES["hospital0"] = pt(fr, m, 3); NODES["hospital_door"] = pt(fr, m, -1); NODES["hospital"] = pt(fr, m, 3); LINKS.append(("hospital_door", "hospital"))
    g.fill(x, G, z + 28, x + 55, G, z + 59, "hh:asphalt"); [g.set(x + a, G, b, "hh:edge_z") for a in range(4, 54, 6) for b in range(z + 46, z + 56)]; SPOTS.extend([["park_ambulance", x + 13, G + 1, z + 51, "s"], ["park_ambulance", x + 25, G + 1, z + 51, "s"], ["park_sedan", x + 37, G + 1, z + 51, "s"]]); g.fill(x, G + 1, z + 28, x, G + 1, z + 57, "iron_bars"); r = rng("hos"); [tree(g, x + 6 + i * 9, z + 31, r) for i in range(6)]
    building(g, x + 58, z + 14, x + 95, z + 45, "senw", 3, "lime", (), "black", "k", 2, tank=False); fr = F(g, x + 58, z + 14, x + 95, z + 45, "s"); m = 18; fr.fill(m - 3, y, 0, m + 4, y + 3, 0, "hh:glazing"); fr.fill(m, y, 0, m + 1, y + 2, 0, AIR); [fr.set(m - 1 + i, y + 4, 0, fr.H(f"sg_police_{i}")) for i in range(3)]; [fr.set(u, y + 1, -1, fr.H("globe")) or fr.set(u, y, -1, "hh:st_lime") for u in (m - 3, m + 4)]
    fr.fill(2, y, 1, fr.U - 3, y + 4, 20, AIR); fr.fill(2, G, 0, fr.U - 3, G, 20, "hh:clinic_tile"); fr.fill(1, y + 5, 1, fr.U - 2, y + 5, 21, "smooth_stone"); [fr.set(u, y + 5, v, "sea_lantern") for u in range(5, 34, 6) for v in (4, 12)]; fr.fill(m - 4, y, 6, m + 5, y, 6, "spruce_planks"); [fr.fill(u, y, 14, u, y + 3, 20, "iron_bars") for u in (4, 10, 16)]; fr.fill(4, y, 14, 16, y + 3, 14, "iron_bars"); [fr.fill(u, y, 14, u, y + 1, 14, AIR) for u in (7, 13)]; PLACES["police0"] = pt(fr, m, 3); NODES["police_door"] = pt(fr, m, -2); NODES["police"] = pt(fr, m, 3); LINKS.append(("police_door", "police")); g.fill(x + 58, G, z + 46, x + 95, G, z + 59, "hh:asphalt"); g.fill(x + 58, G, z, x + 95, G, z + 13, "hh:paver"); [tree(g, x + 62 + i * 8, z + 6, r) for i in range(5)]; SPOTS.extend([["park_police", x + 64, G + 1, z + 53, "s"], ["park_police", x + 70, G + 1, z + 53, "s"], ["park_police", x + 88, G + 1, z + 53, "s"]])
def works(g, x, z):
    """Waterfront works: the training yard, a building site, and Unit 9, which is yours."""
    unit9(g, x + 2, z + 2, x + 41, z + 31); r = rng("works"); g.fill(x, G, z + 32, x + 47, G, z + 59, "gravel"); g.fill(x + 48, G, z, x + 95, G, z + 59, "hh:yard_floor")
    # building site
    I = "hh:steel"; X, Z = x + 6, z + 37
    for a in range(0, 37, 6):
        for b in range(0, 19, 6): g.fill(X + a, G + 1, Z + b, X + a, G + 25, Z + b, I)
    for h in range(5, 26, 5): [g.fill(X, G + h, Z + b, X + 36, G + h, Z + b, I) for b in range(0, 19, 6)]; [g.fill(X + a, G + h, Z, X + a, G + h, Z + 18, I) for a in range(0, 37, 6)]; h < 20 and g.fill(X + 1, G + h, Z + 1, X + 17 + (h % 3) * 6, G + h, Z + 11, "smooth_stone")
    g.walls(x + 1, G + 1, z + 33, x + 46, G + 2, z + 59, "hh:shed"); g.fill(x + 20, G + 1, z + 59, x + 24, G + 2, z + 59, AIR); cx, cz = x + 44, z + 46; g.fill(cx, G + 1, cz, cx, G + 44, cz, "yellow_concrete"); [g.set(cx, G + h, cz, "iron_bars") for h in range(2, 44, 2)]; g.fill(cx - 34, G + 42, cz, cx + 9, G + 42, cz, "yellow_concrete"); g.fill(cx + 6, G + 40, cz - 1, cx + 9, G + 41, cz + 1, "gray_concrete"); g.fill(cx - 28, G + 30, cz, cx - 28, G + 41, cz, "iron_chain[pillar_axis=y]"); g.fill(cx - 30, G + 29, cz, cx - 26, G + 29, cz, I)
    # training yard
    A = x + 48; g.walls(A, G + 1, z, x + 95, G + 3, z + 59, "hh:w_soot"); g.walls(A, G + 4, z, x + 95, G + 4, z + 59, "hh:halcyon_brass"); g.fill(A, G + 1, z + 28, A, G + 4, z + 32, AIR); g.fill(x + 95, G + 1, z + 28, x + 95, G + 4, z + 32, AIR); g.fill(A + 20, G + 1, z, A + 27, G + 4, z, AIR)
    for a in range(48):
        for b in range(60):
            d = math.hypot(a - 24, b - 30)
            if 9.4 < d < 10.6 or d < 1.4: g.set(A + a, G, z + b, "hh:yard_ring")
    [g.fill(A + 6 + i * 6, G + 1, z + 48, A + 8 + i * 6, G + 2 + i, z + 50, "stone_bricks") for i in range(6)]; [(g.set(A + a, G + 1, z + b, H("lamp_base", "n")), g.set(A + a, G + 2, z + b, H("lamp_post", "n")), g.set(A + a, G + 3, z + b, H("lamp_head", "n"))) for a, b in ((3, 3), (44, 3), (3, 56), (44, 56), (12, 18), (36, 18))]
    PLACES["yard"] = (A + 4, G + 1, z + 30); PLACES["yard_centre"] = (A + 24, G + 1, z + 30); NODES["yard_door"] = (A + 24, G + 1, z - 1); NODES["site_door"] = (x + 22, G + 1, z + 60)
def cell_door(fr, h, q): return f"copper_door[door_hinge_bit={str(q == 1).lower()},minecraft:cardinal_direction={CARD[fr.dir['right']]},open_bit=false,upper_block_bit={str(h == 1).lower()}]"
def unit9(g, x0, z0, x1, z1):
    """Your laboratory: a brick garage with a roof light. The door is wide enough to back a van up to and drag someone through."""
    PLACES["lab_spawn"] = ((x0 + x1) // 2, G + 1, z0 + 21)
    y = G + 1; g.fill(x0, G, z0, x1, G, z1, "hh:clinic_tile"); g.fill(x0 + 1, y, z0 + 1, x1 - 1, y + 9, z1 - 1, AIR); g.walls(x0, y, z0, x1, y + 8, z1, "hh:w_soot"); g.walls(x0, y + 9, z0, x1, y + 9, z1, "hh:st_soot"); g.fill(x0 + 1, y + 8, z0 + 1, x1 - 1, y + 8, z1 - 1, "hh:roof_tar"); [g.fill(a, y + 8, z0 + 5, a + 7, y + 8, z1 - 5, "hh:glazing") for a in range(x0 + 4, x1 - 8, 12)]; fr = F(g, x0, z0, x1, z1, "n"); m = fr.U // 2
    fr.fill(m - 4, y, 0, m + 3, y + 4, 0, "hh:halcyon_brass"); fr.fill(m - 3, y, 0, m + 2, y + 3, 0, AIR); fr.fill(m - 3, y + 4, 0, m + 2, y + 4, 0, "hh:shutter"); [fr.set(m - 2 + i, y + 5, 0, fr.H(f"sg_lab_{i}")) for i in range(3)]; [fr.fill(u, y + 1, 0, u + 1, y + 3, 0, "hh:shutter_tag") for u in (4, 8, fr.U - 10, fr.U - 6)]; [upper(F(g, x0, z0, x1, z1, f), 2, 25, y + 3, 1, "soot", "k", 3, rng("u9")) for f in "ew"]
    S = lambda u, h, v, b: fr.set(u, y + h, v, b); fr.fill(m - 3, G, 1, m + 2, G, fr.V - 2, "hh:yard_floor"); [S(u, 7, v, "iron_chain[pillar_axis=y]") or S(u, 6, v, fr.H("lamp_lab")) for u in (8, 14, 25, 31) for v in (8, 16)]
    tables = []
    for u in (8, 14):                                                        # operating tables
        for v in (8, 16): S(u, 0, v, fr.H("table_foot")); S(u, 0, v + 1, fr.H("table_head")); S(u + 1, 0, v + 1, fr.H("drip")); x, z = fr.at(u, v); X, Z = fr.at(u, v + 1); tables.append([x + .5, y + .85, z + .5, X + .5, Z + .5])
    for u in range(14, 18): S(u, 0, fr.V - 2, fr.H("bench")); S(u, 1, fr.V - 2, AIR)
    [S(u, 0, 4, fr.H("bench", "back")) for u in (4, 5, 6)]; S(7, 0, 4, fr.H("centrifuge", "back")); [S(1, 0, v, fr.H("planter", "right")) for v in range(4, 26, 2)]; [(S(u, 0, 14, fr.H("tube_" + c)), S(u, 1, 14, fr.H("tube_" + c + "2"))) for u, c in ((24, "a"), (26, "w"), (28, "d"))]
    fr.fill(1, y, fr.V - 1, fr.U - 2, y + 1, fr.V - 1, "hh:halcyon_tile"); fr.fill(0, y, 1, 0, y + 1, fr.V - 2, "hh:halcyon_tile"); [fr.fill(u, y + 7, 1, u, y + 7, fr.V - 2, "hh:steel") for u in range(3, fr.U - 2, 6)]
    for i, u in enumerate(range(3, 14, 2)): k = "awd"[i % 3]; S(u, 0, fr.V - 2, fr.H("tube_" + k)); S(u, 1, fr.V - 2, fr.H("tube_" + k + "2"))   # figures in culture tubes along the back wall
    for u in range(m - 3, m + 3): S(u, 0, fr.V - 3, fr.H("screens"))                                                                                 # control desk facing the door
    [S(1, h, v, fr.H("rack", "right")) for v in range(27, 29) for h in (0, 1)]
    for u in range(1, 5): S(u, 0, 1, fr.H("rack")); S(u, 1, 1, fr.H("rack"))
    for u in range(fr.U - 14, fr.U - 9): S(u, 0, 1, "barrel[facing_direction=1,open_bit=false]"); u % 2 and S(u, 1, 1, "barrel[facing_direction=3,open_bit=false]")
    cells = []                                                               # holding cells along the east wall
    for i in range(4): v = 4 + i * 6; fr.fill(31, y, v, 37, y + 3, v, "iron_bars"); fr.fill(31, y, v, 31, y + 3, v + 6, "iron_bars"); [S(31, h, v + 2 + q, cell_door(fr, h, q)) for h in (0, 1) for q in (0, 1)]; fr.fill(32, G, v + 1, 37, G, v + 5, "hh:yard_floor"); fr.fill(32, y + 4, v, 37, y + 4, v + 6, "hh:steel"); S(37, 0, v + 2, "white_wool"); x, z = fr.at(34, v + 3); cells.append([x + .5, y, z + .5])
    fr.fill(31, y, 28, 37, y + 3, 28, "iron_bars"); PLACES["lab0"] = pt(fr, m, 3); PLACES["lab_tables"], PLACES["lab_cells"] = tables, cells; NODES["lab_door"] = pt(fr, m, -2)
    c = fr.at(m, fr.V // 2); PLACES["lab_box"] = [x0, z0, x1, z1]
# ---- routes ---------------------------------------------------------------------------------------------------------
def routes(g):
    """Pavement graph for people and lane graph for traffic."""
    y = G + 1; sx = [a + o for a in AVE for o in (1, 22)]; sz = [s + o for s in STR for o in (1, 14)]; c = lambda i, j: f"c{i}_{j}"
    for i, x in enumerate(sx):
        for j, z in enumerate(sz): NODES[c(i, j)] = (x, y, z)
    line = lambda a, b, pts: [LINKS.append(p) for p in zip([a, *pts], [*pts, b])]
    for j, z in enumerate(sz):
        for i in range(len(sx) - 1):
            if i % 2 == 0: LINKS.append((c(i, j), c(i + 1, j))); continue
            mids = []
            for k, x in enumerate(range(sx[i] + 16, sx[i + 1] - 8, 16)): n = f"h{i}_{j}_{k}"; NODES[n] = (x, y, z); mids.append(n)
            line(c(i, j), c(i + 1, j), mids)
    for i, x in enumerate(sx):
        for j in range(len(sz) - 1):
            if j % 2 == 0: LINKS.append((c(i, j), c(i, j + 1))); continue
            mids = []
            for k, z in enumerate(range(sz[j] + 16, sz[j + 1] - 8, 16)): n = f"v{i}_{j}_{k}"; NODES[n] = (x, y, z); mids.append(n)
            line(c(i, j), c(i, j + 1), mids)
    pave = [n for n in NODES if re.match(r"[chv]\d", n)]
    for n in [k for k in NODES if k.endswith("_door") or k in ("park_n", "park_s")]: LINKS.append((n, min(pave, key=lambda q: abs(NODES[q][0] - NODES[n][0]) + abs(NODES[q][2] - NODES[n][2]))))
    # lanes: [x0, z0, x1, z1, kind]; next lanes are joined at crossings
    lanes = []; nxt = []
    def lane(*p): lanes.append(list(p)); return len(lanes) - 1
    av, st = {}, {}
    for i, a in enumerate(AVE):
        for j in range(len(STR) - 1): z0, z1 = STR[j] + 16, STR[j + 1]; av[i, j, "s"] = [lane(a + x, z0 + 1, a + x, z1 - 3.5, "a") for x in (7, 10)]; av[i, j, "n"] = [lane(a + x, z1 - 1, a + x, z0 + 3.5, "a") for x in (17, 13.6)]
    for j, s in enumerate(STR):
        for i in range(len(AVE) - 1): x0, x1 = AVE[i] + 24, AVE[i + 1]; e = j % 2 == 0; st[i, j] = lane(x0 + 1, s + 8, x1 - 3.5, s + 8, "s") if e else lane(x1 - 1, s + 8, x0 + 3.5, s + 8, "s")
    nxt = [[] for _ in lanes]
    def road_out(i, j):
        e = j % 2 == 0; return st.get((i, j) if e else (i - 1, j))
    for (i, j, d), ls in av.items():
        J = j + 1 if d == "s" else j; on = av.get((i, j + 1 if d == "s" else j - 1, d))
        for k, l in enumerate(ls):
            if on: nxt[l].append(on[k])
            o = road_out(i, J); o is not None and nxt[l].append(o)
    for (i, j), l in st.items():
        I = i + 1 if j % 2 == 0 else i; o = road_out(I, j); o is not None and nxt[l].append(o)
        for d, q in (("s", j), ("n", j - 1)): a = av.get((I, q, d)); a and nxt[l].append(a[0])
    bays = []
    for i, a in enumerate(AVE):
        for j in range(len(STR) - 1):
            for z in range(STR[j] + 24, STR[j + 1] - 8, 7): bays.append([a + 5.1, z + .5, "s"]); bays.append([a + 18.9, z + .5, "n"])
    for j, s in enumerate(STR):
        for i in range(len(AVE) - 1):
            for x in range(AVE[i] + 32, AVE[i + 1] - 8, 7): e = "e" if j % 2 == 0 else "w"; bays.append([x + .5, s + 4.1, e]); bays.append([x + .5, s + 11.9, e])
    keep = [PLACES[k] for k in ('engine0', 'lab0')]; bays = [b for b in bays if all(math.hypot(b[0] - k[0], b[1] - k[2]) > 16 for k in keep) and g.get(int(b[0]), G + 1, int(b[1])) in (None, AIR)]
    return lanes, nxt, bays
def check(g):
    """Every link must be walkable: solid floor, two clear blocks, steps of one block at most."""
    bad = []; clear = lambda q: q in (None, AIR) or any(k in q for k in ("carpet", "hh:awn", "short_grass", "poppy", "dandelion", "_leaves"))
    def feet(x, z, y):
        for h in (0, 1, -1):
            b = y + h; f, here = g.get(x, b - 1, z), g.get(x, b, z)
            if here and "stairs" in here and clear(g.get(x, b + 1, z)) and clear(g.get(x, b + 2, z)): return b + 1
            if clear(here) and clear(g.get(x, b + 1, z)) and f and f != AIR and "bars" not in f: return b
    for a, b in LINKS:
        (x0, y0, z0), (x1, y1, z1) = NODES[a], NODES[b]; n = max(abs(x1 - x0), abs(z1 - z0)) * 3 or 1; y = y0
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n); q = feet(x, z, y)
            if q is None: bad.append((a, b, x, y, z, g.get(x, y, z), g.get(x, y - 1, z))); break
            y = q
    return bad
def build():
    NODES.clear(); LINKS.clear(); PLACES.clear(); SPOTS.clear(); KEEP.clear(); g = Grid(W, HT, D); roads(g); blocks(g); sig = signals(g); lanes, nxt, bays = routes(g); furnish(g); return g, sig, lanes, nxt, bays

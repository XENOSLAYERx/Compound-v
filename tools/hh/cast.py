"""Every character and creature, in blocky Minecraft style: 1 pixel per unit, few clean tones, chunky layered pieces.
Front is -z; the character's right is -x. Designs are original to HOTHOUSE (docs/WORLD_BIBLE.md)."""
from . import model
from .model import *

def tones(base):
    b = hexc(base) if isinstance(base, str) else np.asarray(base, float)
    dk = b * np.array([.50, .50, .58]); lt = mix(b, [255, 250, 226], .46)
    return np.array([dk, mix(dk, b, .55), b, mix(b, lt, .48), lt])
class Mat(model.Mat):
    """Each face: lighter top row, darker bottom row, soft two-pixel clusters. No dithering, no outlines."""
    def __init__(self, base, decal=None, glow=False, noise=.8, fold=0, plate=False, alpha=255):
        self.base, self.decal, self.glow, self.noise, self.fold, self.plate, self.alpha = base, decal, glow, noise, fold, plate, alpha; self.ramp = tones(base)
    def but(self, **k):
        d = dict(base=self.base, decal=self.decal, glow=self.glow, noise=self.noise, fold=self.fold, plate=self.plate, alpha=self.alpha); d.update(k); return Mat(**d)
    def paint(self, c):
        w, h, f = c["w"], c["h"], c["face"]; y, x = np.mgrid[0:h, 0:w]; r = rng((c["key"], "n"))
        lvl = np.full((h, w), 2.0) + dict(up=.75, down=-1.1, south=-.15).get(f, 0)
        lvl += (value_noise(w, h, 1.6, (c["key"], 1)) - .5) * self.noise * 1.9
        if f not in ("up", "down"):
            if h > 1: lvl[0] += .7; lvl[-1] -= .7
            if self.plate and h > 1: lvl[0] += .5; lvl[-1] -= .5
            if self.fold: lvl += np.where((x + r.integers(0, 3)) % 3 == 0, -self.fold, self.fold * .3)
        o = np.zeros((h, w, 4)); o[..., :3] = self.ramp[np.clip(np.round(lvl), 0, 4).astype(int)]; o[..., 3] = EMISSIVE_A if self.glow else self.alpha
        if self.decal: self.decal(c, o)
        return o
SIDES = ("north", "south", "east", "west")
def on(faces, fn):
    faces = (faces,) if isinstance(faces, str) else faces
    return lambda c, o: fn(c, o) if c["face"] in faces else None
def chain(*fs): return lambda c, o: [f(c, o) for f in fs if f] and None
def rows(y, h, col, glow=False): 
    t = tones(col)
    def d(c, o):
        if c["face"] in SIDES:
            for i in range(h): px(o, 0, y + i, t[3] if i == 0 else t[2 if i < h - 1 else 1], c["w"], 1, glow)
    return d
def dots(face, col, pts, glow=False): return on(face, lambda c, o: [px(o, x, y, col, 1, 1, glow) for x, y in pts])
def rect(face, col, x, y, w, h, glow=False):
    def d(c, o):
        t = tones(col); px(o, x, y, t[2], w, h, glow); px(o, x, y, t[3], w, 1, glow); h > 1 and px(o, x, y + h - 1, t[1], w, 1, glow)
    return on(face, d)
def hem(k=3):
    """Ragged lower edge for capes and robes."""
    def d(c, o):
        if c["face"] in SIDES:
            n = rng((c["key"], "h")).integers(0, k, c["w"])
            for x, v in enumerate(n): v and o.__setitem__((slice(c["h"] - v, None), x), 0)
        elif c["face"] == "down": o[:] = 0
    return d
def veins(col, thr=.09, cell=2.4):
    def d(c, o): m = np.abs(value_noise(c["w"], c["h"], cell, (c["key"], "v")) - .5) < thr; o[m, :3] = hexc(col); o[m, 3] = EMISSIVE_A
    return d
def gems(cols, p=.12):
    def d(c, o):
        r = rng((c["key"], "g")); m = r.random((c["h"], c["w"])); 
        for i, col in enumerate(cols): q = (m > i * p) & (m < (i + 1) * p); o[q, :3] = hexc(col); o[q, 3] = EMISSIVE_A
    return d

SK = dict(pale="#e8b48e", tan="#c98f62", brown="#96603e", deep="#69422c")
def skin(n): return Mat(SK.get(n, n), noise=.45)
def face(eye="#3a6ea8", brow="#3a2418", mouth="#9a5546", beard=None, stern=False, glasses=None, lips=None):
    def d(c, o):
        s = o[5, 3, :3].copy(); dk, lt = mix(s, [70, 34, 40], .28), mix(s, [255, 240, 214], .3)
        for a, b, k in ((1, 2, 1), (6, 5, 6)): px(o, a, 4, "#f6f3ec"); px(o, b, 4, eye); px(o, min(a, b), 3, brow, 2, 1)
        if stern: px(o, 3, 4, dk); px(o, 4, 4, dk)
        px(o, 3, 5, lt, 2, 1); px(o, 3, 6 if not beard else 5, dk, 2, 1)
        if beard: t = tones(beard); px(o, 0, 5, t[2], 1, 3); px(o, 7, 5, t[2], 1, 3); px(o, 1, 6, t[3], 6, 1); px(o, 1, 7, t[1], 6, 1); px(o, 3, 6, mouth, 2, 1)
        else: px(o, 2, 6, lips or mouth, 4, 1) if lips else px(o, 3, 6, mouth, 2, 1)
        if glasses: t = tones(glasses); px(o, 1, 3, t[2], 2, 1); px(o, 5, 3, t[2], 2, 1); px(o, 0, 4, t[2]); px(o, 7, 4, t[2]); px(o, 3, 4, t[3], 2, 1)
    return d

def skeleton(m, sh=5, arm=12, hip=12):
    m.bone("root", (0, 0, 0)).bone("hips", (0, hip, 0), "root").bone("body", (0, hip, 0), "hips").bone("head", (0, hip + 12, 0), "body")
    for s, n in ((-1, "right"), (1, "left")):
        m.bone(n + "Arm", (s * sh, hip + 10, 0), "body").bone(n + "Forearm", (s * (sh + 1), hip + 6, 0), n + "Arm").bone(n + "Item", (s * (sh + 1), hip + 1, -1), n + "Forearm")
        m.bone(n + "Leg", (s * 2, hip, 0), "hips").bone(n + "Shin", (s * 2, hip / 2, 0), n + "Leg")
    return m
BOTH = ((-1, "right"), (1, "left"))

def human(name, sk, hair, fc, top, sleeve, legs, boot, hand=None, style="short", hairvol=.5, bounds=(3, 3, 1.2)):
    m = skeleton(Model(name, 1, bounds)); S = skin(sk); H = Mat(hair, noise=1.1, fold=.5); hand = hand or S
    ht = tones(hair)
    def side(c, o):
        back = (lambda x: x) if c["face"] == "east" else (lambda x: 7 - x); n = {"short": 4, "long": 8, "fade": 2, "bun": 4}[style]
        for x in range(8):
            top_n = n if back(x) < 4 else (3 if style != "fade" else 1); px(o, x, 0, ht[2 + (x % 3 == 0)], 1, top_n)
    front = lambda c, o: (px(o, 0, 0, ht[3], 8, 1), style != "fade" and (px(o, 0, 1, ht[2], 8, 1), px(o, 0, 2, ht[1]), px(o, 7, 2, ht[1]), px(o, 2, 2, ht[2], 2, 1)), style == "long" and (px(o, 0, 2, ht[2], 1, 5), px(o, 7, 2, ht[2], 1, 5)))
    m.box("head", 0, 24, 0, 8, 8, 8, S, faces={"north": S.but(decal=chain(fc, front)), "up": H, "south": H if style != "fade" else S.but(decal=lambda c, o: px(o, 0, 0, ht[2], 8, 3)), "east": S.but(decal=side), "west": S.but(decal=side)})
    if style in ("short", "long", "bun"): m.box("head", 0, 30, .2, 8, 2, 8, H, inflate=.55)
    if style == "short": m.box("head", 0, 27, 2.6, 8, 3, 3, H, inflate=.5)
    if style == "long": m.box("head", 0, 21.5, 2.8, 8, 9, 3, H, inflate=.55)
    if style == "bun": m.box("head", 0, 28, 2.8, 8, 2, 3, H, inflate=.5); m.box("head", 0, 28.5, 5.5, 4, 4, 3, H)
    m.box("body", 0, 12, 0, 8, 12, 4, top)
    for s, n in BOTH:
        m.box(n + "Arm", s * 6, 18, 0, 4, 6, 4, sleeve); m.box(n + "Forearm", s * 6, 14, 0, 4, 4, 4, sleeve); m.box(n + "Forearm", s * 6, 12, 0, 4, 2, 4, hand)
        m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, legs); m.box(n + "Shin", s * 2, 2, 0, 4, 4, 4, legs); m.box(n + "Shin", s * 2, 0, -.4, 4, 2, 4.8, boot, inflate=.15)
    return m
def belt(m, col, buckle="#e0ac3e", y=12): m.box("body", 0, y, 0, 8, 2, 4, Mat(col, plate=True), inflate=.35); buckle and m.box("body", 0, y - .2, -2.4, 2.6, 2.4, 1, Mat(buckle, plate=True, noise=.2))
def pads(m, mat, w=5, h=3, d=5): [m.box(n + "Arm", s * 6.4, 22, 0, w, h, d, mat, inflate=.1) for s, n in BOTH]
def cuffs(m, mat, y=14, h=2): [m.box(n + "Forearm", s * 6, y, 0, 4, h, 4, mat, inflate=.35) for s, n in BOTH]
def boots(m, mat, h=3): [m.box(n + "Shin", s * 2, 2, 0, 4, h, 4, mat, inflate=.35) for s, n in BOTH]
def skirt(m, mat, L=7, inf=.45): m.box("body", 0, 12 - L, 0, 8, L, 4, mat, inflate=inf)
def cape(m, mat, w=9, L=17): m.bone("cape", (0, 23.5, 2.6), "body"); m.box("cape", 0, 23.5 - L, 3.1, w, L, 1, mat.but(decal=chain(mat.decal, hem())))

GOLD_, STEEL = "#e0ac3e", "#aab4bd"
def citizens():
    out = []; W, Y = "#eef1ea", "#f2cf3a"
    # paramedic: navy, white bands, green cross, red kit bag
    m = human("citizen.paramedic", "brown", "#2a1c18", face(eye="#5b3a22", lips="#a8564c"), Mat("#2d5a92", chain(rows(7, 2, W), rect("north", W, 3, 0, 2, 2), rect("south", W, 2, 1, 4, 4), dots("south", "#2f9c6a", [(3, 1), (4, 1), (2, 2), (3, 2), (4, 2), (5, 2), (2, 3), (3, 3), (4, 3), (5, 3), (3, 4), (4, 4)]))), Mat("#2d5a92", rows(3, 1, W)), Mat("#22375c", rows(2, 1, W)), Mat("#23252e"), Mat("#5ab6d8"), "bun")
    belt(m, "#23252e", None); m.box("body", 5.4, 8, 0, 3, 6, 6, Mat("#d23b2e", chain(rows(0, 1, "#8f231c"), on("west", lambda c, o: (px(o, 2, 1, W, 2, 5), px(o, 1, 2, W, 4, 2)))))); m.cube("body", (-1, 11, -2.5), (2, 14, 5), Mat("#8f231c"), rot=(0, 0, -36), pivot=(0, 18, 0)); out.append(m)
    # firefighter: tan turnout coat, chunky red helmet, yellow tank
    T = Mat("#c79a4c"); B = chain(rows(6, 1, Y), rows(7, 1, W)); m = human("citizen.firefighter", "tan", "#5a3a22", face(eye="#4d7a4a", stern=True, brow="#4a2c18", beard="#5a3a22"), T.but(decal=chain(B, dots("north", "#5a3d1c", [(4, y) for y in range(0, 12, 2)]))), T.but(decal=chain(rows(3, 1, Y), rows(4, 1, W))), T.but(decal=chain(rows(1, 1, Y), rows(2, 1, W))), Mat("#2a2a30"), Mat("#34343c"))
    HL = Mat("#cf2f26", plate=True); skirt(m, T.but(decal=rows(3, 1, Y)), 4, .5); m.box("head", 0, 30, 0, 8, 3, 8, HL, inflate=.8); m.box("head", 0, 29.2, 1.2, 11, 1, 13, HL); m.box("head", 0, 33.6, .2, 2, 1.4, 8, HL); m.box("head", 0, 30.4, -5.2, 4, 4, 1, Mat(GOLD_, on("north", lambda c, o: (px(o, 1, 1, "#7a4d14"), px(o, 2, 2, "#7a4d14"))), plate=True)); pads(m, T, 4.6, 2.4, 4.8)
    m.box("body", 0, 14, 4, 5, 8, 3, Mat(Y, rows(3, 1, "#3a3a40"), plate=True)); out.append(m)
    # police: deep navy, peaked cap, gold badge
    P = Mat("#26407c"); m = human("citizen.police", "deep", "#1b1412", face(eye="#3a2414", stern=True, brow="#1b1412"), P.but(decal=chain(rect("north", "#152448", 3, 0, 2, 6), rect("north", GOLD_, 5, 2, 2, 2), dots("north", "#fff0b8", [(5, 2)]), rect("north", "#1b2f5e", 1, 2, 2, 2))), P.but(decal=dots(("east", "west"), GOLD_, [(1, 1), (2, 1), (1, 2), (2, 2)])), Mat("#1b2a52"), Mat("#1c1d26"), style="fade")
    CP = Mat("#20366c", plate=True); m.box("head", 0, 31, 0, 9, 3, 9, CP, inflate=.3); m.box("head", 0, 29.8, 0, 8, 1.4, 8, Mat("#12182c"), inflate=.45); m.box("head", 0, 29.4, -5.2, 8, 1, 3, Mat("#12182c")); m.box("head", 0, 31.2, -5, 2, 2, 1, Mat(GOLD_, plate=True)); belt(m, "#16171f", GOLD_); m.box("body", -4.8, 9, 0, 2, 4, 3, Mat("#16171f")); m.box("body", 4.8, 10, 0, 2, 3, 2, Mat("#16171f")); m.box("leftArm", 6, 23, -1.6, 2, 2, 2, Mat("#16171f", dots("north", "#5fe08a", [(0, 0)], True))); out.append(m)
    # reporter: mustard trench coat, red hair, press card, big microphone
    M = Mat("#e0a92e", fold=.35); m = human("citizen.reporter", "pale", "#b8472a", face(eye="#3f9068", brow="#8a3018", glasses="#3a2c44", lips="#c4584e"), M.but(decal=chain(rect("north", "#f4efe2", 3, 0, 2, 3), dots("north", "#b5342a", [(3, 3), (4, 3), (4, 4)]), rect("north", W, 5, 5, 2, 3), dots("north", "#b5342a", [(5, 6)]))), M, Mat("#4b4058"), Mat("#7a4024"), style="long")
    skirt(m, M.but(decal=hem(2)), 8, .55); belt(m, "#8a5a1c", GOLD_); pads(m, M, 4.4, 2, 4.6); m.box("rightItem", -6, 9, -2.5, 1, 5, 1, Mat("#26262e")); m.box("rightItem", -6, 14, -2.5, 3, 3, 3, Mat("#5a5d6a", plate=True)); m.box("rightItem", -6, 12.4, -2.5, 3, 1.6, 3, Mat("#cf2f26")); out.append(m)
    # cook: checked shirt, white apron, tall hat
    chk = lambda c, o: c["face"] in SIDES and [px(o, x, y, tones("#c4453a")[1 if (x + y) % 2 else 3]) for y in range(c["h"]) for x in range(c["w"]) if (x // 2 + y // 2) % 2]; AP = Mat("#f0ebdd"); m = human("citizen.cook", "brown", "#1f1512", face(eye="#4a2c18", brow="#1f1512", beard="#2a1c16"), Mat("#c4453a", chk), Mat("#c4453a", chk), Mat("#3a4256"), Mat("#23252e"))
    m.box("body", 0, 6, -2.6, 8, 14, 1, AP.but(decal=chain(rect("north", "#d8d0ba", 2, 8, 4, 3), dots("north", "#8a5230", [(1, 5), (5, 4), (6, 12)])))); belt(m, "#f0ebdd", None); m.box("head", 0, 31, 0, 8, 3, 8, AP.but(plate=True), inflate=.7); m.box("head", 0, 34, 0, 9.6, 4, 9.6, AP); out.append(m)
    # courier: teal jacket, orange helmet, huge delivery cube
    J = Mat("#25a094"); m = human("citizen.courier", "tan", "#33231a", face(eye="#3a2414"), J.but(decal=chain(rows(5, 2, "#ff8038"), rect("north", W, 4, 0, 1, 5))), J.but(decal=rows(2, 2, "#ff8038")), Mat("#2c3040"), Mat("#f0ece0"), Mat("#33343c"))
    HM = Mat("#ff8038", plate=True); m.box("head", 0, 30, 0, 8, 3, 9, HM, inflate=.6); [m.box("head", x, 33.4, 0, 2, 1, 8, HM) for x in (-3, 0, 3)]; BX = Mat("#f0562c", chain(rows(0, 1, "#a8341a"), rect("south", "#fbf2e0", 2, 3, 6, 4), dots("south", "#25a094", [(4, 4), (5, 4), (4, 5), (5, 5)]))); m.box("body", 0, 12, 7.4, 10, 11, 10, BX); [m.box("body", x, 13, 0, 1, 11, 4, Mat("#33343c"), inflate=.3) for x in (-2.6, 2.6)]; boots(m, Mat("#f0ece0"), 1); out.append(m)
    # builder: hi-vis vest, yellow hard hat, tool belt
    V = Mat("#ff7a26"); LY = "#e6ff5a"; m = human("citizen.builder", "pale", "#a86a34", face(eye="#3a6ea8", brow="#8a5424", beard="#a86a34"), Mat("#7a828f"), Mat("#7a828f"), Mat("#4a70a8", fold=.4), Mat("#a8703a"), Mat("#d8ac60"))
    m.box("body", 0, 13, 0, 8, 11, 4, V.but(decal=chain(rows(7, 2, LY), rect(("north", "south"), LY, 1, 0, 1, 7), rect(("north", "south"), LY, 6, 0, 1, 7), rect("north", "#7a828f", 3, 0, 2, 11))), inflate=.4); HH = Mat("#ffd02e", plate=True); m.box("head", 0, 30.4, 0, 8, 3, 8, HH, inflate=.7); m.box("head", 0, 34, 0, 2, 1, 8, HH); m.box("head", 0, 29.8, -5.6, 8, 1, 3, HH); belt(m, "#8a5426", STEEL, 11.6); m.box("body", -5, 7.6, 0, 2, 5, 4, Mat("#8a5426", rows(0, 1, "#5a3414"))); m.box("body", 5, 6, 0, 1, 7, 1, Mat("#b88a4a")); m.box("body", 5, 12, 0, 2, 2, 4, Mat(STEEL, plate=True)); out.append(m)
    # Halcyon clerk: verdigris waistcoat, brass pin, clipboard
    G = Mat("#2f8f7a"); m = human("citizen.clerk", "deep", "#2a1f1c", face(eye="#4a2c18", glasses="#e0ac3e", brow="#1b1412"), Mat("#f2ecdc"), Mat("#f2ecdc", rows(4, 1, GOLD_)), Mat("#4a4658", fold=.4), Mat("#5a3420"), style="fade")
    m.box("body", 0, 13, 0, 8, 11, 4, G.but(decal=chain(rect("north", "#f2ecdc", 3, 0, 2, 4), dots("north", "#b5342a", [(3, 1), (4, 2), (3, 3)]), dots("north", GOLD_, [(6, 3), (4, 6), (4, 8), (6, 4)]))), inflate=.3); belt(m, "#5a3420"); m.box("leftItem", 6, 9.5, -2.4, 6, 8, 1, Mat("#a8703a", on("north", lambda c, o: (px(o, 1, 1, "#fbf6e8", 4, 6), px(o, 1, 2, "#a8a496", 3, 1), px(o, 1, 4, "#a8a496", 4, 1), px(o, 2, 0, STEEL, 2, 1))))); out.append(m)
    # Bindweed runner (street gang): moss hood, knit mask, stuffed bag
    K = Mat("#5a7a3a"); m = human("runner", "pale", "#33421f", face(stern=True, eye="#7fb03a", brow="#33421f"), K.but(decal=chain(rect("north", "#34481f", 3, 0, 2, 12), dots("north", "#d8f09a", [(1, 3), (2, 4), (1, 5), (6, 3), (5, 4), (6, 5)]))), K, Mat("#33343c"), Mat("#d8d4c4"), Mat("#23252e"))
    HD = Mat("#4a6a2e", fold=.3); mask = on("north", lambda c, o: (px(o, 0, 5, tones("#33421f")[2], 8, 3), px(o, 0, 6, tones("#33421f")[3], 8, 1))); m.box("head", 0, 24, 0, 8, 8, 8, HD.but(decal=chain(mask, on("north", lambda c, o: o.__setitem__((slice(1, 5), slice(1, 7)), 0)))), inflate=.7); m.box("head", 0, 30, 5, 6, 3, 2, HD); pads(m, HD, 4.6, 2, 4.8); cuffs(m, Mat("#d8f09a"), 14, 1); belt(m, "#23252e", STEEL)
    m.box("body", 6, 7, 1, 4, 6, 9, Mat("#a8703a", chain(rows(0, 1, "#6a4018"), rect("up", "#7fc46a", 1, 2, 2, 4)))); out.append(m); return out

def heroes():
    out = []
    # Halyard: orange oilskin, cork float collar, rope over one shoulder, sea boots
    O, R_, CO, TE = Mat("#f27a1e", fold=.3), Mat("#e8cd8e", on(SIDES, lambda c, o: [px(o, x, y, tones("#b08a48")[2]) for y in range(c["h"]) for x in range(c["w"]) if (x + y) % 3 == 0])), Mat("#c8935a", plate=True), Mat("#1f9a8c", plate=True)
    m = human("halyard", "deep", "#33221c", face(eye="#ffb03a", brow="#1f1512", stern=True, lips="#9a4a3e"), O.but(decal=chain(rect("north", "#a84a0e", 3, 0, 2, 12), dots("north", "#ffe6a8", [(2, 3), (5, 3), (2, 6), (5, 6), (2, 9), (5, 9)]))), O, Mat("#2c4a66", fold=.4), Mat("#1e3040", plate=True), Mat("#e8cd8e"), "bun", bounds=(4, 3.5, 1.3))
    for x in (-3.2, 0, 3.2): m.box("body", x, 21, -3, 3, 4, 2, CO if x else Mat("#a87440", plate=True)); m.box("body", x, 21, 3, 3, 4, 2, CO if x else Mat("#a87440", plate=True))
    m.cube("body", (-1, 11, -2.8), (2, 13, 5.6), R_, rot=(0, 0, 38), pivot=(0, 17, 0)); skirt(m, O.but(decal=chain(rows(5, 1, "#ffe6a8"), hem(2))), 7, .55); belt(m, "#e8cd8e", GOLD_); m.box("body", -5.6, 7.6, 0, 3, 5, 5, R_); m.box("body", -5.6, 9, 0, 3.4, 2, 2, Mat("#6a4018"))
    pads(m, TE, 5, 2.4, 5); [m.box(n + "Arm", s * 6.4, 20.2, 0, 5, 1.6, 5, O) for s, n in BOTH]; cuffs(m, Mat("#ffe6a8", plate=True), 14, 2); boots(m, Mat("#ffe6a8", plate=True), 3); m.box("head", 0, 28.6, 0, 8, 2, 8, TE, inflate=.7); m.box("head", 3, 24, 5, 2, 5, 1, TE, rot=(16, 0, 8)); m.box("head", 1, 25, 5, 1, 4, 1, TE, rot=(20, 0, -6))
    HK = Mat("#c4d2da", plate=True); m.box("rightItem", -6, 8, -1, 1.4, 6, 1.4, HK); m.box("rightItem", -6, 6.6, -2.4, 1.4, 1.4, 4.2, HK); m.box("rightItem", -6, 8, -3.8, 1.4, 3, 1.4, HK); out.append(m)
    # Tungsten: copper long coat, tall smoked-glass collar, stacked ceramic insulators, live filament down the chest
    C, V, BR, CE = Mat("#d8722e", fold=.3), Mat("#2a3040"), Mat("#f0b848", plate=True), Mat("#f6efdf", plate=True); FL = "#ffe27a"
    m = human("tungsten", "pale", "#ece7d8", face(eye="#4ad0f0", brow="#b8b09c"), V.but(decal=dots("north", FL, [(3, 1), (4, 2), (3, 3), (4, 4), (3, 5), (4, 6), (3, 7), (4, 8), (3, 9)], True)), C, Mat("#343c50"), Mat("#6a3418", plate=True), CE, bounds=(4, 3.5, 1.3))
    for s in (-1, 1): m.box("body", s * 3, 12, 0, 2.6, 12, 4, C.but(decal=rect("north", "#f0b848", 0 if s > 0 else 2, 0, 1, 12)), inflate=.45)
    m.box("body", 0, 12, 2, 8, 12, 1, C, inflate=.45); belt(m, "#6a3418", "#ffe27a"); m.bone("coatL", (3, 12, 1), "body").bone("coatR", (-3, 12, 1), "body")
    for b, s in (("coatR", -1), ("coatL", 1)): m.box(b, s * 2.8, 2, .6, 4.4, 10, 4.4, C.but(decal=chain(rows(7, 1, "#f0b848"), hem(2))), inflate=.3)
    GL = Mat("#4a6a7a", chain(rows(0, 1, "#a8d8e4"), on(SIDES, lambda c, o: px(o, 1, 1, "#d8f4fa", 1, 2))), noise=.4); m.box("body", 0, 23.4, 0, 11, 1.6, 9, BR); m.box("body", 0, 25, 4.4, 11, 6, 1, GL); [m.box("body", s * 5, 25, 1.4, 1, 5, 5, GL) for s in (-1, 1)]
    for s, n in BOTH:
        m.box(n + "Arm", s * 6.6, 22.6, 0, 5.4, 2, 5.4, BR); m.box(n + "Arm", s * 6.6, 21, 0, 4.6, 1.6, 4.8, C)
        for i, w in enumerate((5.6, 5.1, 4.6)): m.box(n + "Forearm", s * 6, 13.6 + i * 1.7, 0, w, 1.1, w, CE)
        m.box(n + "Item", s * 6, 10.8, 0, 2, 1.4, 2, Mat(FL, glow=True))
    m.box("head", 0, 31.4, -3, 8, 2.4, 3, Mat("#ece7d8", fold=.5), inflate=.4, rot=(-14, 0, 0)); boots(m, BR, 1); out.append(m); return out

AMBER, GOLD, MAG, TEAL, CORAL, CREAM = "#ffa62e", "#ffe08a", "#ff4aac", "#2ee8d0", "#ff7a60", "#ffe9d6"
def mobface(eye, teeth="#e8e0c4", dark="#1c2014"):
    return lambda c, o: (px(o, 1, 4, dark, 2, 1), px(o, 5, 4, dark, 2, 1), px(o, 2, 4, eye, 1, 1, True), px(o, 5, 4, eye, 1, 1, True), px(o, 1, 3, mix(o[2, 2, :3], [0, 0, 0], .4), 2, 1), px(o, 5, 3, mix(o[2, 2, :3], [0, 0, 0], .4), 2, 1), px(o, 2, 6, dark, 4, 1), px(o, 2, 6, teeth), px(o, 5, 6, teeth))
def petal_mat(): return Mat(CORAL, chain(rows(0, 1, CREAM), on(("north", "south"), lambda c, o: px(o, c["w"] // 2, 1, "#ffb49e", 1, c["h"] - 1))), noise=.5)
def zombies():
    out = []
    # Rootbound: huge banded bark arms, amber in the seams
    m = skeleton(Model("subject.zombie_perennial", 1, (4, 4, 1.4)), sh=8, hip=11); Z, BK, AM, LG = Mat("#74a052"), Mat("#80542e", plate=True), Mat("#80542e", veins(AMBER, .13)), Mat("#3f5a7a")
    m.box("body", 0, 11, 0, 10, 6, 6, Z); m.box("body", 0, 17, 0, 14, 8, 8, AM); m.box("body", 0, 23, 0, 15, 3, 9, BK); m.box("body", 0, 15.6, 0, 11, 2, 7, BK); m.bone("mane", (0, 26, 3), "body")
    for x, L in ((-5, 5), (-1, 8), (3.4, 6)): m.box("mane", x, 25, 3, 2, L, 2, BK, rot=(24, 0, x * 5))
    m.box("head", 0, 22, -5, 8, 8, 8, Z, faces={"north": Z.but(decal=mobface(AMBER))}); m.box("head", 0, 28, -5, 9, 3, 9, BK); m.box("head", 0, 21, -6.4, 9, 2, 6, BK); [m.box("head", s * 4.4, 30, -5, 2, 5, 2, BK, rot=(0, 0, s * 22)) for s in (-1, 1)]
    for s, n in BOTH:
        m.box(n + "Arm", s * 10, 15, 0, 6, 9, 6, AM); m.box(n + "Arm", s * 10.4, 22.4, 0, 8, 4, 8, BK); m.box(n + "Forearm", s * 10, 5, 0, 6, 10, 6, Z); m.box(n + "Forearm", s * 10, 10.6, 0, 7, 3, 7, BK); m.box(n + "Forearm", s * 10, 7, 0, 7, 3, 7, AM); m.box(n + "Forearm", s * 10, 2.4, 0, 8, 4.4, 8, BK)
        m.box(n + "Leg", s * 3, 5, 0, 5, 6, 5, LG); m.box(n + "Shin", s * 3, 0, 0, 6, 5, 6, BK)
    out.append(m)
    # Marrow Split: half teal, half magenta, one crystal-plated arm, a second head
    m = skeleton(Model("subject.zombie_wildtype", 1, (4, 3.5, 1.3))); F, MC, TC = Mat("#7a8aa0"), Mat("#a83a98", gems([MAG], .16), plate=True), Mat("#248f94", gems([TEAL], .16), plate=True)
    split = on("north", lambda c, o: [px(o, 3 + (y // 2) % 2, y, MAG if y % 4 < 2 else TEAL, 1, 1, True) for y in range(12)]); m.box("body", 0, 12, 0, 8, 12, 4, F.but(decal=split)); m.box("body", -2.6, 20, 0, 5, 5, 6, MC); m.box("body", 2.6, 12, 0, 4, 4, 5, TC)
    m.box("head", 0, 24, 0, 8, 8, 8, F, faces={"north": F.but(decal=chain(mobface(TEAL), lambda c, o: px(o, 5, 3, MAG, 2, 2, True)))}); m.box("head", 2.4, 31, 1, 3, 5, 3, MC, rot=(0, 0, 16)); m.box("head", -1.4, 31.4, 2, 2, 4, 2, TC, rot=(0, 0, -14)); m.bone("bud", (-6, 25, 0), "body"); m.box("bud", -7, 25, 0, 5, 5, 5, F, faces={"north": F.but(decal=lambda c, o: (px(o, 0, 2, "#1c1424", 2, 1), px(o, 3, 2, "#1c1424", 2, 1), px(o, 1, 2, MAG, 1, 1, True), px(o, 3, 2, MAG, 1, 1, True), px(o, 1, 4, "#1c1424", 3, 1)))})
    m.box("rightArm", -7, 16, 0, 5, 8, 5, F); m.box("rightArm", -7.4, 19, 0, 7, 4, 7, MC); m.box("rightForearm", -7.6, 5, 0, 6, 11, 6, F); m.box("rightForearm", -7.6, 11, 0, 7.6, 3.4, 7.6, TC); m.box("rightForearm", -7.6, 7, 0, 7.6, 3.4, 7.6, MC); m.box("rightForearm", -7.6, 2, 0, 9, 4.4, 9, TC); m.box("rightForearm", -11, 11, 0, 2, 6, 2, MC, rot=(0, 0, 26))
    m.box("leftArm", 6, 18, 0, 4, 6, 4, F); m.box("leftForearm", 6, 12, 0, 4, 6, 4, F)
    for s, n in BOTH: m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, Mat("#4a3f78")); m.box(n + "Shin", s * 2, 0, 0, 4, 6, 4, F)
    m.box("leftShin", 2, 0, 0, 4, 4, 4, TC, inflate=.4); out.append(m)
    # Bloomed: green, slender, a coral flower collar
    m = skeleton(Model("subject.zombie_daylily", 1, (4, 3.5, 1.4))); ST, DK, PT = Mat("#8cc45a"), Mat("#4f8a3e", plate=True), petal_mat()
    m.box("body", 0, 12, 0, 8, 12, 4, ST.but(decal=chain(rows(8, 1, "#4f8a3e"), dots("north", CORAL, [(2, 3), (5, 5), (3, 7)])))); m.box("body", 0, 11.6, 0, 8, 2, 4, DK, inflate=.4); skirt(m, DK.but(decal=hem(3), plate=False, fold=.6), 6, .5); m.box("head", 0, 24, 0, 8, 8, 8, ST, faces={"north": ST.but(decal=mobface(CORAL, "#ffe9d6", "#24381a"))}); m.bone("ruff", (0, 24, 0), "head")
    for i in range(8): b = f"petal{i}"; m.bone(b, (0, 24, 0), "ruff", rot=[0, i * 45, 0]); m.cube(b, (-2.5, 24, -5), (5, 8 if i % 2 else 7, 1), PT, rot=(80 if i in (0, 1, 7) else 52, 0, 0), pivot=(0, 24, -4))
    for x in (-2, 0, 2): m.box("head", x, 32, 0, 1, 4 - abs(x) / 2, 1, ST); m.box("head", x, 35.6 - abs(x) / 2, 0, 2, 2, 2, Mat("#ffd84a", glow=True))
    for s, n in BOTH: m.box(n + "Arm", s * 6, 18, 0, 4, 6, 4, ST); m.box(n + "Forearm", s * 6, 12, 0, 4, 6, 4, ST); m.box(n + "Forearm", s * 6, 14, 0, 4, 2, 4, DK, inflate=.35); m.box(n + "Forearm", s * 6, 11, 0, 5, 2, 5, PT); m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, ST); m.box(n + "Shin", s * 2, 0, 0, 4, 6, 4, ST); m.box(n + "Shin", s * 2, 0, 0, 4, 2, 4, DK, inflate=.35)
    out.append(m); return out

def quad(name, bounds=(3, 2.5, .8)):
    m = Model(name, 1, bounds); m.bone("root", (0, 0, 0)).bone("body", (0, 9, 0), "root").bone("head", (0, 11, -6), "body").bone("jaw", (0, 9.5, -9), "head").bone("tail", (0, 11, 7), "body")
    for n, x, z in (("legFR", -2, -4), ("legFL", 2, -4), ("legBR", -2, 5), ("legBL", 2, 5)): m.bone(n, (x, 8, z), "root").bone(n + "2", (x, 4, z), n)
    return m
def wolves():
    out = []
    def base(m, fur, mane, sock, eye):
        m.box("body", 0, 6, 2, 6, 6, 10, fur); m.box("body", 0, 5.4, -4, 8, 7.4, 6, mane)
        ef = lambda c, o: (px(o, 0, 2, "#1a1418", 2, 1), px(o, 4, 2, "#1a1418", 2, 1), px(o, 1, 2, eye, 1, 1, True), px(o, 4, 2, eye, 1, 1, True))
        m.box("head", 0, 9, -8.5, 6, 6, 5, fur, faces={"north": fur.but(decal=ef)}); m.box("head", 0, 10, -12.5, 3, 2, 4, sock, faces={"north": sock.but(decal=lambda c, o: px(o, 1, 0, "#1a1418"))}); m.box("jaw", 0, 9, -12.2, 3, 1, 4, sock); [m.box("head", s * 2, 15, -7.6, 2, 3, 1, mane) for s in (-1, 1)]
        for n, x, z in (("legFR", -2, -4), ("legFL", 2, -4), ("legBR", -2, 5), ("legBL", 2, 5)): m.box(n, x, 4, z, 2.6, 4, 2.8, fur); m.box(n + "2", x, 0, z, 2.6, 4, 2.6, sock)
    BK = Mat("#80542e", plate=True); m = quad("subject.wolf_perennial", (4, 3, 1)); base(m, Mat("#a8895e"), Mat("#80542e", veins(AMBER, .12)), Mat("#5a3a22"), AMBER)   # Antlered: bark plates, amber mane
    for i, z in enumerate((-2, 1.5, 5)): m.box("body", 0, 11.6, z, 7, 1.6, 3, BK, rot=(-8, 0, 0))
    for s in (-1, 1): m.box("head", s * 2.6, 16, -7, 1.4, 6, 1.4, BK, rot=(0, 0, s * 26)); m.box("head", s * 6, 19.6, -7, 1.4, 4, 1.4, BK, rot=(0, 0, s * -18)); m.box("head", s * 4, 19, -8.4, 1.4, 1.4, 3, BK)
    m.box("tail", 0, 10, 10.4, 3, 3, 7, Mat("#80542e", veins(AMBER, .16)), rot=(-22, 0, 0), pivot=(0, 11, 7)); out.append(m)
    m = quad("subject.wolf_wildtype", (4, 3, 1)); MC, TC = Mat("#a83a98", gems([MAG], .2), plate=True), Mat("#248f94", gems([TEAL], .2), plate=True); base(m, Mat("#4a4470"), Mat("#5a4a8a"), Mat("#2e2a4a"), MAG); m.bone("tail2", (0, 11, 7), "body")   # Two-Tail: crystal ridge
    for i, z in enumerate((-5, -2, 1, 4)): m.box("body", 0, 11.6, z, 2.4, (6, 7, 5, 4)[i], 2.4, MC if i % 2 else TC, rot=(-20, 0, 12 if i % 2 else -12))
    m.box("tail", -1.6, 10, 11, 2.4, 2.4, 9, MC, rot=(-26, -18, 0), pivot=(0, 11, 7)); m.box("tail2", 1.6, 10, 11, 2.4, 2.4, 9, TC, rot=(-26, 18, 0), pivot=(0, 11, 7)); [m.box("legF" + a + "2", x, 1, -4, 3.6, 2, 3.6, M_) for a, x, M_ in (("R", -2, MC), ("L", 2, TC))]; out.append(m)
    m = quad("subject.wolf_daylily", (4, 3, 1)); PT = petal_mat(); base(m, Mat("#f4dcc0"), Mat("#fbeedd"), Mat("#d89a78"), CORAL); m.bone("ruff", (0, 11.5, -6), "body")   # Petal Hound: flower collar and tail
    for i in range(8): m.cube("ruff", (-2, 12.4, -6.6), (4, 6 if i % 2 else 5, 1), PT, rot=(14, 0, i * 45), pivot=(0, 11, -6))
    m.box("tail", 0, 10.4, 10, 1.6, 1.6, 7, Mat("#8cc45a"), rot=(-24, 0, 0), pivot=(0, 11, 7)); [m.cube("tail", (-1.5, 13.4, 13), (3, 4, 1), PT, rot=(-50, 0, i * 90), pivot=(0, 13.6, 13.4)) for i in range(4)]; m.box("tail", 0, 12.6, 13.4, 2, 2, 2, Mat("#ffd84a", glow=True)); out.append(m); return out

def bones_subjects():
    out = []; B = Mat("#e2ddcc", noise=.6)
    def base(m, eye):
        sk = lambda c, o: (px(o, 1, 4, "#2a2424", 2, 2), px(o, 5, 4, "#2a2424", 2, 2), px(o, 2, 4, eye, 1, 1, True), px(o, 5, 4, eye, 1, 1, True), px(o, 3, 5, "#8a8474", 2, 1), px(o, 1, 7, "#2a2424", 6, 1), [px(o, x, 7, "#e2ddcc") for x in (2, 4, 6)])
        m.box("head", 0, 24, 0, 8, 8, 8, B, faces={"north": B.but(decal=sk)}); m.box("body", 0, 12, 1, 2, 12, 2, B); m.box("body", 0, 12, 0, 6, 2, 3, B); m.box("body", 0, 22, 0, 8, 2, 4, B)
        for y in (15, 18): m.box("body", 0, y, 0, 8, 2, 4, B.but(plate=True))
        for s, n in BOTH: m.box(n + "Arm", s * 5, 18, 0, 2, 6, 2, B); m.box(n + "Forearm", s * 5, 12, 0, 2, 6, 2, B); m.box(n + "Leg", s * 2, 6, 0, 2, 6, 2, B); m.box(n + "Shin", s * 2, 0, 0, 2, 6, 2, B)
    m = skeleton(Model("subject.skeleton_perennial", 1, (3, 3.5, 1.3)), sh=4); base(m, AMBER); RS = Mat("#e88a1c", gems([GOLD], .16), plate=True); m.bone("core", (0, 17.5, 0), "body")   # Resin Archer
    m.box("core", 0, 14, -1, 5, 7, 4, RS); m.box("core", 0, 16, -2.6, 3, 3, 1.4, Mat("#fff0b8", glow=True)); m.box("head", 0, 30.4, 0, 8, 2, 8, RS, inflate=.6); m.box("head", 0, 32.4, 0, 2, 3, 6, RS); pads(m, RS, 4.4, 3, 4.4); m.box("leftForearm", 5, 13, 0, 4, 3, 4, RS); [m.box(n + "Shin", s * 2, 1, 0, 3.4, 3, 3.4, RS) for s, n in BOTH]
    m.box("rightItem", -5, 9, -1, 1.6, 8, 1.6, RS); m.box("rightItem", -5, 16, 0, 1.6, 5, 1.6, RS, rot=(-28, 0, 0)); m.box("rightItem", -5, 5, 0, 1.6, 5, 1.6, RS, rot=(28, 0, 0)); out.append(m)
    m = skeleton(Model("subject.skeleton_wildtype", 1, (3.5, 3.5, 1.3)), sh=4); base(m, MAG); MC, TC = Mat("#a83a98", gems([MAG], .2), plate=True), Mat("#248f94", gems([TEAL], .2), plate=True)   # Four-Hand
    for s, n, M_ in ((-1, "right", MC), (1, "left", TC)): m.bone(n + "Arm2", (s * 4, 18, 1), "body").bone(n + "Forearm2", (s * 5, 13, 1), n + "Arm2"); m.box(n + "Arm2", s * 5, 13, 1, 3, 5, 3, M_); m.box(n + "Forearm2", s * 5, 7, 1, 3, 6, 3, M_); m.box(n + "Forearm2", s * 5, 4, 0, 1.6, 4, 1.6, M_); m.box("head", s * 3, 31, 0, 2, 6, 2, M_, rot=(0, 0, s * 20)); m.box(n + "Arm", s * 5.6, 21.6, 0, 4, 3, 4, M_)
    m.box("body", 0, 12, 0, 7, 2, 4, MC, inflate=.3); out.append(m)
    m = skeleton(Model("subject.skeleton_daylily", 1, (3, 3.5, 1.3)), sh=4); base(m, CORAL); G, PT = Mat("#5fa046", plate=True), petal_mat(); m.bone("ruff", (0, 32, 0), "head")   # Garland
    for i in range(6): m.cube("ruff", (-2, 32, -4), (4, 5, 1), PT, rot=(56, i * 60, 0), pivot=(0, 32, 0))
    m.box("head", 0, 31.6, 0, 4, 2, 4, Mat("#ffd84a", glow=True)); m.box("body", 0, 14, 0, 9, 1.4, 5, G); m.box("body", 0, 20, 0, 9, 1.4, 5, G); m.box("body", 0, 12, 0, 7, 2, 4, G, inflate=.3)
    for s, n in BOTH: m.box(n + "Forearm", s * 5, 14, 0, 3, 1.4, 3, G); m.box(n + "Shin", s * 2, 3, 0, 3, 1.4, 3, G); m.box(n + "Arm", s * 5.6, 22, 0, 4, 2, 4, PT)
    m.box("rightItem", -5, 6, -1, 1, 13, 1, G); m.box("rightItem", -5, 18, -1, 4, 3, 4, PT); m.box("rightItem", -5, 20, -1, 2, 2, 2, Mat("#ffd84a", glow=True)); out.append(m); return out

def props():
    out = []; m = skeleton(Model("fx.afterimage", 1, (3, 3, 1.2))); G = Mat("#7fe8ff", on(SIDES, lambda c, o: [px(o, 0, y, "#d9fbff", c["w"], 1, False, 170) for y in range(0, c["h"], 2)]), noise=0, alpha=130)
    m.box("head", 0, 24, 0, 8, 8, 8, G); m.box("body", 0, 12, 0, 8, 12, 4, G)
    for s, n in BOTH: m.box(n + "Arm", s * 6, 18, 0, 4, 6, 4, G); m.box(n + "Forearm", s * 6, 12, 0, 4, 6, 4, G); m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, G); m.box(n + "Shin", s * 2, 0, 0, 4, 6, 4, G)
    out.append(m); m = Model("fx.rubble", 1, (9, 3, .6)); m.bone("root", (0, 0, 0)); A = Mat("#5a5d68", noise=1.2)
    for i in range(12):
        a = math.radians(i * 30); r = 22 + (i % 3) * 5; b = f"slab{i}"; x, z = math.sin(a) * r, -math.cos(a) * r; m.bone(b, (x, 0, z), "root", rot=[0, i * 30, 0]); w = 9 + i % 4 * 2; m.cube(b, (x - w / 2, -9, z - 2), (w, 11 + (i * 5) % 7, 4), A if i % 4 else A.but(decal=rect("up", "#f2cf3a", 2, 0, 2, 4)), rot=(-24 - (i % 3) * 7, 0, (i % 2) * 10 - 5), pivot=(x, 0, z))
    out.append(m); m = Model("fx.cage", 1, (4, 4, 0)); m.bone("root", (0, 0, 0)); R = Mat("#ffb64a", on(SIDES + ("up", "down"), lambda c, o: [px(o, x, y, "#b8621a", 1, 1, True) for y in range(c["h"]) for x in range(c["w"]) if (x + y) % 3 == 0]), glow=True)
    for k in range(3):
        b = f"ring{k}"; m.bone(b, (0, 0, 0), "root"); [m.cube(b, (-4, 15, -1), (8, 2, 2), R, rot=(0, 0, i * 30), pivot=(0, 0, 0)) for i in range(12)]
    out.append(m); m = Model("dummy", 1, (3, 3, 1)); m.bone("root", (0, 0, 0)).bone("spring", (0, 4, 0), "root").bone("body", (0, 8, 0), "spring").bone("head", (0, 26, 0), "body"); BR, CV = Mat("#d8a03a", plate=True), Mat("#ead9ae", fold=.4)
    m.box("root", 0, 0, 0, 14, 2, 14, Mat("#4a5558", plate=True)); m.box("root", 0, 2, 0, 9, 2, 9, BR); [m.box("spring", 0, 4 + i * 1.5, 0, 6 - i % 2 * 2, 1, 6 - i % 2 * 2, Mat(STEEL)) for i in range(3)]
    m.box("body", 0, 8, 0, 10, 16, 6, CV.but(decal=on("north", lambda c, o: [px(o, 5 - r, 8 - r, col, r * 2, r * 2) for r, col in ((4, "#cf2f26"), (3, "#f6efdf"), (2, "#cf2f26"), (1, "#ffe08a"))]))); m.box("body", 0, 9, 0, 10, 2, 6, BR, inflate=.4); m.box("body", 0, 20, 0, 18, 3, 3, Mat("#a8703a")); m.box("head", 0, 25, 0, 8, 8, 8, CV, faces={"north": CV.but(decal=lambda c, o: (px(o, 1, 3, "#33283a", 2, 2), px(o, 5, 3, "#33283a", 2, 2), px(o, 2, 6, "#33283a", 4, 1)))}); m.box("head", 0, 33, 0, 4, 2, 4, BR); out.append(m); return out

ALL = lambda: citizens() + heroes() + zombies() + wolves() + bones_subjects() + props()

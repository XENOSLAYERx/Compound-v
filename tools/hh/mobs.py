"""Everything a sap can make, drawn like a Minecraft superhero skin: standard blocky bodies, flat colour in soft two-pixel patches,
big costume shapes (collar, belt, gloves, boots, one emblem) and the power in one place.
Three teams: Perennial = caped heroes in verdigris and brass. Wildtype = hooded villains in black and violet, one hand magenta and one
teal. Daylily = fire users in charcoal and coral. Style studied from the owner's own picture; every design here is original."""
from .cast import *
from .cast import Mat, chain, on, rect, rows, hem, skeleton, tones, SIDES, BOTH
AMB, AMBL, HOT, MAG, TEAL = "#ff9a1f", "#ffd45e", "#fff4c0", "#ff3fae", "#35f0dc"
FC, FO, FY, FW = "#e8432a", "#ff8a1f", "#ffc23d", "#fff0b0"
VERD, DEEP, BRASS, CREAM = "#1f8576", "#175f56", "#eab038", "#efe6cf"
INK, VIO, VIOL = "#2b2538", "#5b3f96", "#8b6bd0"
COAL, CORAL = "#34323e", "#ec5a3c"
STEEL_, LEATHER = "#a9b2bc", "#7a4a2c"

# ---- painting ------------------------------------------------------------------------------------------------------
def soft(c, k=1.):
    b = hexc(c) if isinstance(c, str) else np.asarray(c, float); dk = b * np.array([.72, .72, .78]); lt = mix(b, [255, 252, 236], .30); return np.array([mix(b, dk, q * k) if q > 0 else mix(b, lt, -q * k) for q in (.85, .42, 0, -.4, -.8)])
class Flat(Mat):
    """The house style: one colour, soft two-pixel patches one shade either way, no outlines and no banding."""
    def __init__(self, base, decal=None, rough=1.): super().__init__(base, decal); self.rough = rough; self.ramp = soft(base)
    def but(self, **k): return Flat(k.get("base", self.base), k.get("decal", self.decal), k.get("rough", self.rough))
    def paint(self, c):
        w, h = c["w"], c["h"]; r = rng((c["key"], "fl")); y, x = np.mgrid[0:h, 0:w]; ox, oy = r.integers(0, 2, 2); g = r.random(((h + 3) // 2 + 1, (w + 3) // 2 + 1)); v = g[(y + oy) // 2, (x + ox) // 2]
        q = np.where(v < .22 * self.rough, 1, np.where(v > 1 - .26 * self.rough, 3, 2)); o = np.zeros((h, w, 4)); o[..., :3] = self.ramp[q]; o[..., 3] = 255
        if self.decal: self.decal(c, o)
        return o
class Clear(Mat):
    """Paints only its decal; what is underneath shows through."""
    def __init__(s, decal): super().__init__("#000000", decal)
    def paint(s, c): o = np.zeros((c["h"], c["w"], 4)); s.decal(c, o); return o
FIRE, PINK, CYAN = (FO, FY, FW, FC), (MAG, "#ff8fd2", "#fff0fa", "#c4238a"), (TEAL, "#a4fff0", "#f4fffd", "#17a69a")
class Energy(Mat):
    """Power as a surface: patches of mid, light, white-hot and deep. `fray` breaks up the top edge so the sleeve shows through."""
    def __init__(self, cols, fray=0, bright=0.): super().__init__(cols[0]); self.cols, self.fray, self.bright = cols, fray, bright
    def paint(self, c):
        w, h, f = c["w"], c["h"], c["face"]; r = rng((c["key"], "en")); y, x = np.mgrid[0:h, 0:w]; n = value_noise(w, h, 1.7, (c["key"], 5)) + (r.random((h, w)) - .5) * .22 + self.bright
        i = np.where(n > .74, 2, np.where(n > .55, 1, np.where(n < .3, 3, 0))); o = np.zeros((h, w, 4)); o[..., :3] = np.array([hexc(q) for q in self.cols])[i]; o[..., 3] = EMISSIVE_A
        if self.fray and f in SIDES:
            for k in range(w): o[:int(r.integers(0, self.fray + 1)), k] = 0
        elif self.fray and f == "up": o[:] = 0
        return o
def art(face, lines, pal, x=0, y=0):
    """Pixel art by letter. A palette entry is a colour, or (colour, True) to glow. '.' leaves the surface alone."""
    def d(c, o):
        for j, row in enumerate(lines):
            for i, ch in enumerate(row):
                if ch in pal: v = pal[ch]; v = v if isinstance(v, tuple) else (v, False); px(o, x + i, y + j, v[0], 1, 1, v[1])
    return on(face, d)
def band(y, h, col, glow=False):
    """A stripe in the flat style."""
    t = soft(col)
    def d(c, o):
        if c["face"] in SIDES:
            r = rng((c["key"], "bd", y))
            for i in range(0, c["w"], 2): px(o, i, y, t[int(r.integers(1, 4))] if not glow else col, 2, h, glow)
    return d
def torn(col, k=3):
    """Ragged lower edge with something else showing below it."""
    t = soft(col)
    def d(c, o):
        if c["face"] in SIDES:
            r = rng((c["key"], "t"))
            for x in range(0, c["w"], 2): h = int(r.integers(0, k + 1)); h and px(o, x, c["h"] - h, t[2 + x // 2 % 2], 2, h)
        elif c["face"] == "down": o[..., :3] = t[1]
    return d

# ---- costume pieces ------------------------------------------------------------------------------------------------
def body(m, torso, belt=None, buckle=None): 
    m.box("body", 0, 12, 0, 8, 12, 4, torso)
    if belt: m.box("body", 0, 12, 0, 8, 2, 4, Flat(belt, art("north", (".bb.", ".bb."), {"b": buckle}, 2) if buckle else None, .7), inflate=.3)
def limbs(m, sleeve, glove=None, leg=None, boot=None, gy=5, by=5):
    """Standard four-pixel arms and legs. Gloves start at the elbow and boots at the knee, one size up."""
    for s, n in BOTH:
        if sleeve: m.box(n + "Arm", s * 6, 18, 0, 4, 6, 4, sleeve); m.box(n + "Forearm", s * 6, 12, 0, 4, 6, 4, sleeve)
        if glove: m.box(n + "Forearm", s * 6, 12, 0, 4, gy, 4, glove[s > 0] if isinstance(glove, tuple) else glove, inflate=.28)
        if leg: m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, leg); m.box(n + "Shin", s * 2, 0, 0, 4, 6, 4, leg)
        if boot: m.box(n + "Shin", s * 2, 0, 0, 4, by, 4, boot, inflate=.28)
def cloak(m, mat, trim, w=10, L=19, z=2.9): m.bone("cape", (0, 23.6, z), "body"); m.box("cape", 0, 23.6 - L, z + .4, w, L, 1, mat.but(decal=chain(band(0, 1, trim), hem(3))), rot=(6, 0, 0), pivot=(0, 23.6, z))
def hood(m, mat, trim, peak=True):
    """Deep hood, open at the front, with a lit edge round the face."""
    t = soft(trim)
    def cut(c, o): w, h = c["w"], c["h"]; px(o, 0, 1, t[2], w, h); px(o, 0, 0, mat.ramp[2], w, 1); px(o, 0, 0, mat.ramp[1], 1, h); px(o, w - 1, 0, mat.ramp[2], 1, h); o[2:, 2:w - 2] = 0
    m.box("head", 0, 23.6, .2, 10, 9.4, 9.8, mat, faces={"north": Mat(mat.base, cut), "down": Clear(lambda c, o: None)}); m.box("head", 0, 33, 1.2, 7, 1, 7, mat)
    if peak: m.box("head", 0, 26, 5.6, 7, 6, 2, mat)
def bow(m, limb, string):
    """Lies across the left hand, so raising the arm to aim stands it upright."""
    m.box("leftItem", 6, 11, 0, 2, 2, 6, Flat(LEATHER)); 
    for k in (-1, 1): m.cube("leftItem", (5.2, 11.2, 3 if k > 0 else -9), (1.6, 1.6, 6), Flat(limb), rot=(k * 20, 0, 0), pivot=(6, 12, k * 3)); m.cube("leftItem", (5.4, 13.2, 8.2 if k > 0 else -12.2), (1.2, 1.4, 4), Flat(limb), rot=(k * 52, 0, 0), pivot=(6, 13.8, k * 8.6))
    m.box("leftItem", 6, 16.4, 0, .5, .5, 20, Mat(string, glow=True, noise=0))
def sword(m, bone, x, y, z, en):
    """Points forward from a hanging hand, the way a held item does."""
    m.box(bone, x, y, z - .5, 1, 1.4, 4, Flat("#1d1a26")); m.box(bone, x, y - 1.2, z - 3, 1.4, 4, 1, Flat(STEEL_)); m.box(bone, x, y - .4, z - 8.6, 1, 2.4, 10, Energy(en, bright=.1)); m.box(bone, x, y + .2, z - 14.4, 1, 1.4, 2, Energy(en, bright=.2))
def brute(m, chest, waist, sleeve, fist, leg, boot, belt=None):
    """The strongman build: a wide chest, ordinary legs and forearms like barrels. Bones match `skeleton(sh=8)`."""
    m.box("body", 0, 15, 0, 12, 9, 6, chest); m.box("body", 0, 12, 0, 10, 3, 5, waist); belt and m.box("body", 0, 11.6, 0, 10, 2, 5, belt, inflate=.3)
    for s, n in BOTH: m.box(n + "Arm", s * 8.6, 17, 0, 5, 7, 5, sleeve); m.box(n + "Forearm", s * 9.2, 9, 0, 7, 9, 7, fist); m.box(n + "Leg", s * 2.6, 6, 0, 5, 6, 5, leg); m.box(n + "Shin", s * 2.6, 0, 0, 5, 6, 5, leg); m.box(n + "Shin", s * 2.6, 0, 0, 5, 5, 5, boot, inflate=.3)

# ---- heads ---------------------------------------------------------------------------------------------------------
G_SKIN, SHIRT, TROU, BONE = "#5f9440", "#1f9a94", "#443c9c", "#d9d5c6"
def zombie_head(m, a, b, base=G_SKIN, extra=None):
    g = soft(base); P = {"d": g[0], "l": g[3], "K": "#16200f", "a": (a, True), "b": (b, True), "w": "#e4dfc4"}
    m.box("head", 0, 24, 0, 8, 8, 8, Flat(base), faces={"north": Flat(base, chain(art("north", ("........", ".ll..ll.", "........", "ddd..ddd", "Kaa..bbK", "...dd...", "..KKKK..", "..wKKw.."), P), extra))})
def skull(m, a, b, extra=None):
    g = soft(BONE); P = {"K": "#26221f", "a": (a, True), "b": (b, True), "d": g[0], "l": g[4]}
    m.box("head", 0, 24, 0, 8, 8, 8, Flat(BONE, rough=.7), faces={"north": Flat(BONE, chain(art("north", (".llllll.", "........", "........", "KKK..KKK", "KaK..KbK", "...KK...", ".dKdKdK.", ".d.d.d.."), P), extra), .7)})
def bones(m, core, legs=True):
    """The plain skeleton: thin arms and legs, and a rib cage with real gaps and something lit behind it."""
    g = soft(BONE); m.bone("core", (0, 18, 0), "body")
    def ribs(c, o):
        if c["face"] in SIDES: [o.__setitem__(slice(j, j + 1), 0) for j in range(1, c["h"], 2)]; c["face"] in ("north", "south") and px(o, 3, 0, g[3], 2, c["h"])
    m.box("body", 0, 15, 0, 8, 9, 4, Flat(BONE, ribs, .6)); m.box("core", 0, 16, 0, 6, 7, 2.4, core); m.box("body", 0, 12, 0, 2, 3, 2, Flat(BONE)); B = Flat(BONE, rough=.6)
    for s, n in BOTH:
        m.box(n + "Arm", s * 5.4, 18, 0, 2, 6, 2, B); m.box(n + "Forearm", s * 5.4, 12, 0, 2, 6, 2, B)
        if legs: m.box(n + "Leg", s * 2, 6, 0, 2, 6, 2, B); m.box(n + "Shin", s * 2, 0, 0, 2, 6, 2, B)

# ---- zombies -------------------------------------------------------------------------------------------------------
def zombies():
    out = []; K = Flat(G_SKIN); T = Flat(TROU)
    # Bulwark: the strongman. Shirt split down the front, prison irons it has already broken.
    m = skeleton(Model("subject.zombie_perennial", 1, (4.4, 3.8, 1.5)), sh=8); g = soft(G_SKIN); s_ = soft(SHIRT); P = {"g": g[2], "l": g[3], "d": g[0], "s": s_[0]}
    zombie_head(m, AMB, AMB); brute(m, Flat(SHIRT, chain(art("north", ("...glllg....", "....gllg....", "....ggdg....", ".....gd.....", ".....gdg....", "....ggdg....", "....llgll...", "...dddgddd..", "..gg.g.gg.g."), P), on(("east", "west", "south"), torn(G_SKIN, 2)))), Flat(G_SKIN, art("north", (".ll.dd.ll.", ".dd.dd.dd."), P)), Flat(G_SKIN, chain(band(0, 2, SHIRT), lambda c, o: c["face"] == "up" and o.__setitem__((Ellipsis, slice(0, 3)), s_[2]))), Flat(G_SKIN, art("north", ("",) * 7 + ("d.d.d.d",), P)), Flat(TROU, torn(G_SKIN, 2)), K, Flat(LEATHER, art("north", ("yy", "yy"), {"y": BRASS}, 4)))
    for s, n in BOTH: m.box(n + "Forearm", s * 9.2, 13, 0, 7, 2, 7, Flat(STEEL_, art("north", (".A.", ".A."), {"A": (AMB, True)}, 2)), inflate=.35); [m.box(n + "Forearm", s * 12.9, y, z, 1, 2, 1.6, Flat("#7f8893")) for y, z in ((11.4, 0), (9.6, .5))]
    out.append(m)
    # Breach: a villain in a muzzle. Black and violet, one enormous live fist.
    m = skeleton(Model("subject.zombie_wildtype", 1, (4.2, 3.6, 1.4))); B2 = "#7aa583"; t = soft(STEEL_); v = {"V": VIO, "v": VIOL, "M": (MAG, True), "T": (TEAL, True), "K": "#191521", "S": t[2], "s": t[0]}
    zombie_head(m, MAG, TEAL, B2, art("north", ("KssKKssK", "SKSKSKSS", "SKSKSKSS"), v, 0, 5)); m.box("head", 0, 24, 0, 8, 3, 8, Clear(on(("east", "west", "south"), lambda c, o: (px(o, 0, 0, t[1], 8, 1), c["face"] != "south" and px(o, 0 if c["face"] == "east" else 4, 0, t[2], 4, 3)))), inflate=.2)
    body(m, Flat(INK, chain(art("north", ("VVV..VVV", ".VV..VV.", "...MM...", "..MM....", ".MMMM...", "...MMT..", "....TT..", "...TTTT.", ".....TT.", "....TT.."), v), art("south", ("VVVVVVVV", ".VVVVVV."), v))), VIO, STEEL_)
    limbs(m, Flat(INK), None, Flat(TROU), Flat(INK)); m.box("leftForearm", 6, 12, 0, 4, 3, 4, Flat(B2), inflate=.05); m.box("leftForearm", 6, 15, 0, 4, 2, 4, Flat(STEEL_), inflate=.3); m.box("rightArm", -6, 21, 0, 5, 3, 5, Flat(VIO)); m.box("rightForearm", -6.6, 9.6, 0, 7, 8, 7, Energy(PINK)); m.box("rightForearm", -6.6, 17, 0, 6, 2, 6, Flat(STEEL_)); m.bone("bud", (-6, 26, 0), "body"); [m.box("bud", x, y, z, w, w, w, Energy(PINK), rot=(20, 30, 0)) for x, y, z, w in ((-11.6, 19, -2, 1.6), (-9.4, 23.6, 2.6, 1.2), (-12, 13.4, 3, 1.2))]; out.append(m)
    # Cinder: the ordinary zombie with its hair, arms and feet alight.
    m = skeleton(Model("subject.zombie_daylily", 1, (3.4, 3.6, 1.4))); zombie_head(m, FY, FY); k_ = {"K": COAL, "k": "#24222c", "o": (FO, True), "y": (FW, True)}
    body(m, Flat(SHIRT, chain(art("north", ("........", "........", "...oo...", "..oyyo..", "..oyyo..", "...oo...", "...K....", "K..KK..K", "KK.KKK.K", "KKKKKKKK", "KKkKKkKK", "KKKKKKKK"), k_), on(("east", "west", "south"), torn(COAL, 5))))); limbs(m, None, None, Flat(TROU, torn(COAL, 2)), Energy(FIRE, 2), by=4); fire_arms(m, SHIRT); fire_hair(m); out.append(m); return out
def fire_arms(m, sleeve):
    for s, n in BOTH: m.box(n + "Arm", s * 6, 18, 0, 4, 6, 4, Energy(FIRE)); m.box(n + "Forearm", s * 6, 12, 0, 4, 6, 4, Energy(FIRE, bright=.06)); m.box(n + "Arm", s * 6, 22, 0, 4, 2, 4, Flat(sleeve, hem(1)), inflate=.2); m.bone(n + "Flame", (s * 6, 12, 2), n + "Forearm"); m.box(n + "Flame", s * 6, 13, 2.6, 3, 3, 1.4, Energy(FIRE)); m.box(n + "Flame", s * 6, 15, 3, 2, 2, 1.4, Energy(FIRE))
def fire_hair(m):
    """Hair in the ordinary hair shape, only it is burning, with two steps trailing off the back."""
    m.bone("flame", (0, 31, 1), "head"); m.box("flame", 0, 29.8, .3, 8, 2.6, 8, Energy(FIRE, 0), inflate=.8); m.box("flame", 0, 26, 2.8, 8, 4, 3, Energy(FIRE), inflate=.75); m.box("flame", 0, 32.6, 1.4, 5, 1.6, 5, Energy(FIRE)); m.box("flame", .5, 33.6, 3, 3, 1.8, 3, Energy(FIRE)); m.box("flame", 1, 31, 5.6, 2, 3, 2, Energy(FIRE))

# ---- wolves --------------------------------------------------------------------------------------------------------
def wolf(name, k, top, side, belly, eyes, bounds, nose="#1c1a20", mane=None, tail=None, paws=None, flank=None, twin=False):
    """The familiar blocky wolf at size k: box head, square snout, thick mane, straight legs."""
    m = Model(name, 1, bounds); m.bone("root", (0, 0, 0)).bone("body", (0, 8 * k, 0), "root").bone("head", (0, 11 * k, -6.4 * k), "body").bone("jaw", (0, 9 * k, -10 * k), "head").bone("tail", (0, 12.4 * k, 7.4 * k), "body"); twin and m.bone("tail2", (0, 12.4 * k, 7.4 * k), "body")
    for n, a, z in (("legFR", -1.7, -4), ("legFL", 1.7, -4), ("legBR", -1.7, 5.6), ("legBL", 1.7, 5.6)): m.bone(n, (a * k, 8 * k, z * k), "root").bone(n + "2", (a * k, 4 * k, z * k), n)
    B = lambda b, x, y, z, w, h, d, mat, **q: m.box(b, x * k, y * k, z * k, w * k, h * k, d * k, mat, **q); tp, bl = soft(top), soft(belly)
    def coat(c, o):
        f, w, h = c["face"], c["w"], c["h"]; r = rng((c["key"], "ct")); g = r.integers(1, 4, (h // 2 + 1, w // 2 + 1))
        for y in range(h):
            for x in range(w):
                j = (x // 2) % 2
                if f == "up" or f in SIDES and y < h * .34 + j: o[y, x, :3] = tp[g[y // 2, x // 2]]
                elif f == "down" or f in SIDES and y >= h * .78 + j: o[y, x, :3] = bl[g[y // 2, x // 2]]
    F = Flat(side, chain(coat, flank)); L = Flat(belly); e0, e1 = eyes
    def fc(c, o):
        w, h = c["w"], c["h"]; coat(c, o); q = max(1, round(w / 8)); r = int(h * .42); b = round(w * .5 - 1.5 * k / 1.0); px(o, 0, int(h * .62), bl[2], w, h); px(o, w // 2 - q, 0, soft(side)[3], 2 * q, r)
        for s, e in ((0, e0), (1, e1)): x = q if not s else w - 3 * q; px(o, x, r - q, tp[1], 2 * q, q); px(o, x, r, "#18161c", 2 * q, q); px(o, x + (q if not s else 0), r, e, q, q, True)
    B("body", 0, 7, 3, 6, 6, 9, F); B("body", 0, 6.5, -4, 8, 7.4, 6.4, mane or F); B("head", 0, 8.4, -9, 6, 6, 4, Flat(side, coat), faces={"north": Flat(side, fc)}); B("head", 0, 9.4, -12.6, 3, 2.2, 4, Flat(belly), faces={"north": Flat(belly, on("north", lambda c, o: px(o, max(0, c["w"] // 2 - 1), 0, nose, max(2, c["w"] - 2 * (c["w"] // 2 - 1)), max(1, c["h"] // 2)))), "up": Flat(side)}); B("jaw", 0, 8.4, -12.4, 2.8, 1, 3.8, Flat(belly, on("up", lambda c, o: px(o, 0, 0, "#c4525a", c["w"], c["h"]))))
    for s in (-1, 1): B("head", s * 2, 14.4, -8.4, 2, 2, 1, Flat(top, on("north", lambda c, o: px(o, c["w"] // 2 - (c["w"] > 3), c["h"] // 2, "#c98a86", max(1, c["w"] // 2), c["h"]))))
    for n, a, z in (("legFR", -1.7, -4), ("legFL", 1.7, -4), ("legBR", -1.7, 5.6), ("legBL", 1.7, 5.6)): B(n, a, 3.8, z, 2, 4.4, 2, Flat(side)); B(n + "2", a, 0, z, 2, 4, 2, L); paws and B(n + "2", a, 0, z, 2, 2.4, 2, paws[a > 0], inflate=.3)
    for b, s in ((("tail", -1), ("tail2", 1)) if twin else (("tail", 0),)): p = (0, 12.4 * k, 7.4 * k); r = (-48, s * 24, 0); tl = tail[s > 0] if tail else Flat(top); m.cube(b, (-k, 11.2 * k, 7 * k), (2 * k, 2 * k, 5 * k), Flat(side, coat), rot=r, pivot=p); m.cube(b, (-1.3 * k, 10.9 * k, 11.6 * k), (2.6 * k, 2.6 * k, 4.4 * k), tl, rot=r, pivot=p)
    return m, B
def harness(B, m, k, col, trim, light, cape=False):
    """Collar, chest strap and a badge: this animal is on somebody's team."""
    C = Flat(col); B("body", 0, 6.4, -3.2, 8, 7.6, 2, C, inflate=.3 * k); B("body", 0, 9.4, -7.3, 6.8, 5, 1.2, Flat(trim), inflate=.1); B("body", 0, 7.4, -7.5, 2.6, 2.6, 1, Flat(trim, on("north", lambda c, o: px(o, c["w"] // 2 - 1, c["h"] // 2 - 1, light, 2, 2, True))))
    if cape: m.bone("cape", (0, 14.2 * k, -3 * k), "body"); B("cape", 0, 14, 2.6, 7.4, .6, 12, Flat(CREAM, lambda c, o: c["face"] == "up" and [px(o, x, c["h"] - int(v), "#000", 1, 9, False, 0) for x, v in enumerate(rng((k, "cp")).integers(0, 4, c["w"])) if v])); [B("cape", s * 3.9, 11.4, 1.6, .6, 3, 9.6, Flat(CREAM, hem(3))) for s in (-1, 1)]; B("cape", 0, 13.9, -3.2, 8, 1, 1.4, Flat(trim), inflate=.2)
def zig(col): return on(("east", "west"), lambda c, o: [px(o, x, int(c["h"] * .42) + (0, 1, 2, 1)[(x // 2) % 4], col[c["face"] == "east"], 1, 2, True) for x in range(c["w"])])
def wolves():
    out = []; k = 1.9; m, B = wolf("subject.wolf_perennial", k, "#4e4f5a", "#8a8b93", "#dcd2bd", (AMB, AMB), (5, 4, 1.4)); harness(B, m, k, VERD, BRASS, AMB, True); [B(n + "2", a, 1.6, -4, 2, 1.6, 2, Flat(BRASS), inflate=.35) for n, a in (("legFR", -1.7), ("legFL", 1.7))]; out.append(m)
    k = 1.3; m, B = wolf("subject.wolf_wildtype", k, "#1f1b2b", "#352e48", "#5b4f78", (MAG, TEAL), (4, 3, 1.1), flank=zig((TEAL, MAG)), tail=(Energy(PINK), Energy(CYAN)), paws=(Energy(PINK, 1), Energy(CYAN, 1)), twin=True); harness(B, m, k, VIO, STEEL_, MAG); [B("body", x, 13.8, z, 1, 1.6, 1, Flat(STEEL_)) for x in (-2, 0, 2) for z in (-3.2,)]; out.append(m)
    m, B = wolf("subject.wolf_daylily", k, "#3d3238", "#7a4a3a", "#f0dcb8", (FY, FY), (4, 3, 1.1), mane=Energy(FIRE), tail=(Energy(FIRE),) * 2, paws=(Energy(FIRE, 1),) * 2); m.bone("ruff", (0, 12 * k, -4 * k), "body"); B("ruff", 0, 13.4, -4, 5, 1.6, 5, Energy(FIRE)); B("ruff", 0, 14.6, -3.2, 3, 1.4, 3, Energy(FIRE)); B("body", 0, 9.4, -7.3, 6.8, 4.6, 1.2, Flat(CORAL)); B("body", 0, 7.6, -7.6, 2, 2, 1, Flat(BRASS)); out.append(m); return out

ARM2, FORE2 = -112, -50  # how far the raised arms and their elbows swing out and up
# ---- skeletons -----------------------------------------------------------------------------------------------------
def skeletons():
    """Skeletons first: bare skull, ribs, arms and legs, each with one simple costume over them."""
    out = []; V, DP, BR, B = Flat(VERD), Flat(DEEP), Flat(BRASS), Flat(BONE, rough=.6)
    # Longwatch: the archer. Hood, cape, belt, bracers and boots, and a bow with a lit string.
    m = skeleton(Model("subject.skeleton_perennial", 1, (4, 3.8, 1.4))); bones(m, Mat(AMB, glow=True, noise=.3)); skull(m, AMB, AMB); hood(m, V, BRASS); m.box("body", 0, 21.4, 0, 8, 2.6, 4, V.but(decal=hem(1)), inflate=.5); m.box("body", 0, 12, 0, 8, 2, 4, BR.but(decal=art("north", ("aa", "aa"), {"a": (AMB, True)}, 3)), inflate=.2); cloak(m, V, BRASS, 9, 16, 2.6)
    for s, n in BOTH: m.box(n + "Arm", s * 5.4, 21, 0, 3, 3, 3, V, inflate=.2); m.box(n + "Forearm", s * 5.4, 13.6, 0, 3, 4, 3, BR); m.box(n + "Shin", s * 2, 0, 0, 3, 5, 3, DP, inflate=.1)
    bow(m, BRASS, HOT); out.append(m)
    # Fourblade: the duellist. Headband, crossed straps, and a second pair of arms held up behind the first.
    m = skeleton(Model("subject.skeleton_wildtype", 1, (4.6, 3.8, 1.4))); U = Flat(VIO); bones(m, Mat(MAG, glow=True, noise=.2, decal=lambda c, o: c["face"] in ("north", "south", "up", "down") and [px(o, x, y, TEAL, 1, 1, True) for y in range(c["h"]) for x in range(c["w"]) if (x >= c["w"] / 2) == (c["face"] != "south")])); skull(m, MAG, TEAL)
    X = lambda c, o: c["face"] in ("north", "south") and [px(o, x, y, soft(VIO)[2 + (x // 2) % 2], 2, 1) for y in range(9) for x in (min(6, y * 6 // 8), max(0, 6 - y * 6 // 8))]
    m.box("head", 0, 24, 0, 8, 3, 8, Flat(INK), inflate=.25); m.box("head", 0, 29.6, 0, 8, 1.6, 8, U, inflate=.3); [m.box("head", dx, 25 + dx, 5.4, 1.4, 5, .8, U, rot=(24, 0, dx * 12)) for dx in (-1, 1)]; m.box("body", 0, 15, 0, 8, 9, 4, Clear(X), inflate=.25); m.box("body", 0, 12, 0, 8, 2, 4, U.but(decal=art("north", ("ss", "ss"), {"s": STEEL_}, 3)), inflate=.2); m.box("body", 0, 9.4, 0, 8, 3, 4, Flat(INK, hem(2)), inflate=.1)
    for s, n, E in ((-1, "right", PINK), (1, "left", CYAN)):
        m.box(n + "Forearm", s * 5.4, 14, 0, 3, 3, 3, U); sword(m, n + "Forearm", s * 5.4, 11.6, 0, E); m.box(n + "Shin", s * 2, 0, 0, 3, 5, 3, U, inflate=.1)
        m.bone(n + "Arm2", (s * 4, 22, 2.6), "body", rot=[0, 0, ARM2 * s]).bone(n + "Forearm2", (s * 4, 16, 2.6), n + "Arm2", rot=[0, 0, FORE2 * s]); m.box(n + "Arm2", s * 4, 16, 2.6, 2, 6, 2, B); m.box(n + "Forearm2", s * 4, 10, 2.6, 2, 6, 2, B); m.box(n + "Forearm2", s * 4, 12, 2.6, 3, 3, 3, U)
        m.box(n + "Forearm2", s * 4, 9, 2.6, 1.4, 1.2, 4, Flat(STEEL_)); m.box(n + "Forearm2", s * 4, -.6, 2.6, 1, 9.6, 2.4, Energy(E, bright=.1)); m.box(n + "Forearm2", s * 4, -2.4, 2.6, 1, 1.8, 1.4, Energy(E, bright=.2))
    out.append(m)
    # Pyre: the sorcerer. An open coral robe, a fire burning inside the ribs, and burning hands.
    m = skeleton(Model("subject.skeleton_daylily", 1, (4, 4, 1.5))); trim = soft(BRASS); R = Flat(CORAL); bones(m, Energy((FO, FC, FY, FC))); skull(m, FY, FY); hood(m, R, CREAM, False)
    front = lambda gap: on("north", lambda c, o: (o.__setitem__((slice(None), slice(gap, c["w"] - gap)), 0), px(o, gap - 1, 0, trim[2], 1, c["h"]), px(o, c["w"] - gap, 0, trim[2], 1, c["h"])))
    m.box("body", 0, 12, 0, 8, 12, 4, R.but(decal=front(2)), inflate=.5); m.box("body", 0, 11.6, 0, 8, 2, 4, Flat("#8e2f2a", art("north", ("yy", "yy"), {"y": BRASS}, 3)), inflate=.7); m.box("body", 0, 2, 0, 9, 10, 6, R.but(decal=chain(front(3), hem(3))), inflate=.1); m.bone("flame", (0, 16, 0), "body"); m.box("flame", 0, 16.4, 0, 3, 6, 2.6, Energy(FIRE))
    for s, n in BOTH: m.box(n + "Arm", s * 5.6, 17.4, 0, 4, 6.6, 4, R.but(decal=band(5, 1, BRASS)), inflate=.25); m.box(n + "Forearm", s * 5.4, 11.4, 0, 3, 4, 3, Energy(FIRE, 1, bright=.1), inflate=.1); m.bone(n + "Flame", (s * 5.4, 12, 1), n + "Forearm"); m.box(n + "Flame", s * 5.4, 12.4, 2, 2, 2.4, 1.2, Energy(FIRE))
    out.append(m); return out

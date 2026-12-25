"""The nine laboratory subjects. Rule for every one: a few big masses, heavy shoulders, a low head, one bright accent.
Perennial = bigger and armoured, amber. Wildtype = crystal growing out of it, magenta and teal. Daylily = burning up from inside, coral.
Studied for proportion only: photographs of wolves and athletes, and the build of Mojang's Warden, Ravager and Iron Golem. Nothing is copied."""
from .cast import *
from .cast import Mat, chain, on, rows, tones, SIDES
G_SKIN, SHIRT, TROU = "#5d8c3f", "#1a9490", "#3c3690"
AMB, AMBL, HOT = "#ff9a1f", "#ffd45e", "#fff4c0"
MAG, TEAL = "#ff3fae", "#35f0dc"
FC, FO, FY, FW = "#f2452f", "#ff7f2a", "#ffc23d", "#fff3b8"

# ---- painting ------------------------------------------------------------------------------------------------------
def art(face, lines, pal, x=0, y=0):
    """Pixel art by letter. A palette entry is a colour, or (colour, True) to glow. '.' leaves the surface alone."""
    def d(c, o):
        for j, row in enumerate(lines):
            for i, ch in enumerate(row):
                if ch in pal: v = pal[ch]; v = v if isinstance(v, tuple) else (v, False); px(o, x + i, y + j, v[0], 1, 1, v[1])
    return on(face, d)
def tone_pal(base, chars="Ddml L"):
    t = tones(base); return {"D": t[0], "d": t[1], "m": t[2], "l": t[3], "L": t[4]}
def vein(col, hot=None, n=1, fork=.35):
    """A lit crack that runs the height of the face and forks. Drawn as a path, never as speckle."""
    def d(c, o):
        if c["face"] not in SIDES: return
        r = rng((c["key"], "v")); w, h = c["w"], c["h"]
        for k in range(n):
            x = int(r.integers(1, max(2, w - 1))); s = 1 if r.random() < .5 else -1
            for y in range(h):
                px(o, x, y, hot if hot and y % 5 == 2 else col, 1, 1, True)
                if y % 3 == 2: x = int(np.clip(x + s, 0, w - 1)); px(o, x, y, col, 1, 1, True)
                if r.random() < .16: s = -s
                if w > 5 and r.random() < fork * .4: [px(o, x - s * q, y + q // 2, col, 1, 1, True) for q in (1, 2)]
    return d
class Fur(Mat):
    """Overlapping tufts that point down and back, dark along the top, pale underneath."""
    def __init__(self, base, under=None, step=6, top=None): super().__init__(base, noise=.5); self.under, self.step, self.top = under, step, top
    def but(self, **k): m = Fur(self.base, self.under, self.step, self.top); m.decal = k.get("decal", self.decal); return m
    def paint(self, c):
        w, h, f = c["w"], c["h"], c["face"]; y, x = np.mgrid[0:h, 0:w]; r = rng((c["key"], "fur")); k = int(r.integers(6)); z = np.array([0, 1, 2, 3, 2, 1])[(x + k) % 6]; row = (y + z) // self.step; z = np.array([0, 1, 2, 3, 2, 1])[(x + k + 3 * (row % 2)) % 6]
        lvl = np.full((h, w), 2.) + (value_noise(w, h, 4, (c["key"], 3)) - .5) * .8 + (.35 - y / max(1, h) * .7 if f in SIDES else 0); q = (y + z) % self.step
        lvl += np.where(q == 0, -.75, 0) + np.where((q == 1) & (z == 0), .8, 0)
        if f == "up": lvl += -.2
        if f == "down": lvl -= 1
        o = np.zeros((h, w, 4)); o[..., 3] = 255; o[..., :3] = self.ramp[np.clip(np.round(lvl), 0, 4).astype(int)]
        if self.under and f in SIDES and h > 4: u = tones(self.under); e = y + z > h - max(2, h // 3); o[e, :3] = u[np.clip(np.round(lvl), 0, 4).astype(int)][e]
        if self.under and f == "down": o[..., :3] = tones(self.under)[1]
        if self.top: t = tones(self.top); e = (f == "up") | ((f in SIDES) & (y + z < max(2, h // 4))); o[e, :3] = t[np.clip(np.round(lvl), 0, 4).astype(int)][e]
        if self.decal: self.decal(c, o)
        return o
class Crystal(Mat):
    """Three flat facets with slanted edges, a lit rim and a hot core line."""
    def __init__(self, base, rim, core=None): super().__init__(base, noise=.2); self.rim, self.core = rim, core
    def paint(self, c):
        w, h, f = c["w"], c["h"], c["face"]; y, x = np.mgrid[0:h, 0:w]; r = rng((c["key"], "x")); k = .25 if r.random() < .5 else -.25; u = (x + k * (y - h / 2)) / max(1, w)
        lvl = np.where(u < .3, 3.2, np.where(u < .68, 2.1, .9)); lvl = lvl + dict(up=.8, down=-.8).get(f, 0); o = np.zeros((h, w, 4)); o[..., 3] = 255; o[..., :3] = self.ramp[np.clip(np.round(lvl), 0, 4).astype(int)]
        if w > 3 and h > 3 and self.core:
            for j in range(1, h - 1): i = int(round(w * .3 - k * (j - h / 2))); 0 <= i < w and px(o, i, j, self.core, 1, 1, True)
        if f in SIDES: px(o, 0, 0, self.rim, w, 1, True)
        elif f == "up": px(o, 0, 0, self.rim, w, h, True)
        return o
class Flame(Mat):
    """Glowing bands from white-hot at the root to red at the tip, with a stepped edge between bands."""
    def __init__(self, a=0., b=1.): super().__init__(FO, noise=0); self.a, self.b = a, b
    def paint(self, c):
        w, h, f = c["w"], c["h"], c["face"]; y, x = np.mgrid[0:h, 0:w]; r = rng((c["key"], "f")); z = np.array([0, 1, 1.6, .6])[(x + int(r.integers(4))) % 4]
        v = self.a + (self.b - self.a) * (1 - (y + z * .8) / max(1, h)) if f in SIDES else np.full((h, w), self.b if f == "up" else self.a); cols = np.array([hexc(q) for q in (FW, FY, FO, FC, "#c22a26")]); o = np.zeros((h, w, 4)); o[..., :3] = cols[np.clip((v * 4.6).astype(int), 0, 4)]; o[..., 3] = EMISSIVE_A; return o
def shard(m, bone, x, y, z, w, h, mat, rot):
    p = (x, y, z); a, b = round(h * .55, 1), round(h * .28, 1)
    for ww, y0, hh in ((w, 0, a), (w * .66, a, b), (w * .33, a + b, h - a - b)): ww = max(1, round(ww)); m.cube(bone, (x - ww / 2, y + y0, z - ww / 2), (ww, hh, ww), mat, rot=rot, pivot=p)
def tongue(m, bone, x, y, z, w, h, rot=(0, 0, 0)):
    p = (x, y, z)
    for ww, y0, hh, a, b in ((w, 0, h * .42, .1, .5), (w * .7, h * .38, h * .36, .45, .78), (w * .36, h * .7, h * .3, .75, 1)): ww = max(1, round(ww)); m.cube(bone, (x - ww / 2, y + y0, z - ww / 2), (ww, round(hh, 1), ww), Flame(a, b), rot=rot, pivot=p)
def rig(m, hip, neck, sh, el, hand, leg, lean=0):
    """Human skeleton with free proportions. The lean is part of the pose at rest, and head and arms counter it."""
    m.bone("root", (0, 0, 0)).bone("hips", (0, hip, 0), "root").bone("body", (0, hip, 0), "hips", rot=[lean, 0, 0]).bone("head", neck, "body", rot=[-lean, 0, 0])
    for s, n in BOTH:
        m.bone(n + "Arm", (s * sh[0], sh[1], sh[2]), "body", rot=[-lean, 0, 0]).bone(n + "Forearm", (s * el[0], el[1], el[2]), n + "Arm").bone(n + "Item", (s * hand[0], hand[1], hand[2]), n + "Forearm"); m.bone(n + "Leg", (s * leg, hip, 0), "hips").bone(n + "Shin", (s * leg, hip / 2, 0), n + "Leg")
    return m
WOODB = Mat("#6b452a", on(SIDES + ("up",), lambda c, o: [px(o, x, 0, tones("#6b452a")[0], 1, c["h"]) for x in range(int(rng((c["key"], "q")).integers(1, 3)), c["w"], 4)]), plate=True, noise=.5)
def torn(sk, k=4):
    t = tones(sk)
    def d(c, o):
        if c["face"] in SIDES:
            r = rng((c["key"], "t")); h = 1
            for x in range(c["w"]): h = int(np.clip(h + r.integers(-1, 2), 0, k)); h and px(o, x, c["h"] - h, t[2] if x % 3 else t[3], 1, h); h and px(o, x, c["h"] - h, t[1], 1, 1)
    return d

# ---- zombies -------------------------------------------------------------------------------------------------------
def zombies():
    out = []; P = tone_pal(G_SKIN); st = tones(SHIRT)
    # Bulwark: twice the zombie. Fists like paving stones, bark grown over the shoulders, an amber heart showing.
    m = rig(Model("subject.zombie_perennial", 1, (5, 4.4, 1.6)), 14, (0, 33, -5), (13, 32, -1), (14, 21, -1), (14, 6, -2), 5, 12); S = Mat(G_SKIN, noise=.55); T = Mat(TROU, noise=.5, fold=.25); C = {**P, "s": st[2], "S": st[1], "t": st[3], "a": (AMB, True), "A": (AMBL, True), "H": (HOT, True)}
    m.box("body", 0, 12, 0, 14, 5, 9, T); m.box("body", 0, 16, 0, 13, 7, 9, S.but(decal=art("north", ("ddllll.D.lllldd"[:13], "d.llll.D.llll", "dddddddDddddd", ".llllldDlllll", ".lll.ldDl.lll", "dddddddDddddd", "..lll..D..lll"), P)))
    chest = ("tttts.LLLLL..DLLLLL.LL", "sssss.lllllll.Dlllllll", "sssss.lllllll.Dlllllll", "ssssS.lllllll.Dllllllll", "sssS.llllllll.D.llllll", "ssS..llllll.aa.D.lllll", "sS...lllll.aAAaD..llll", "sS..lllll.aAHHAa...lll", "S...llll..aAHHAa..llll", "S..dlll...aAAAa..lllld", ".dDDdd..a..aaa.dddddDD", "..DDDDDaDDd.a.DDDDDDD.", "...ddda.dD..a..Dddddd.", ".....a...D.a...D......", "....a.....a.....a.....")
    m.box("body", 0, 22, -.5, 22, 13, 13, S.but(decal=chain(art("north", [r[:22] for r in chest][:13], C), on(("south",), lambda c, o: (px(o, 0, 0, st[2], 22, 9), px(o, 0, 0, st[3], 22, 1), [px(o, x, 9, st[2 - x % 2], 1, int(rng(("bk", x)).integers(0, 4))) for x in range(22)], px(o, 10, 0, st[1], 2, 9))), on(("east",), lambda c, o: (px(o, 0, 0, st[2], 13, 3), px(o, 3, 3, st[2], 10, 2))), on("west", lambda c, o: (px(o, 0, 0, st[2], 13, 5), px(o, 0, 5, st[1], 9, 1)))))); m.box("body", 0, 34, 2, 16, 4, 9, S)
    m.bone("mane", (0, 35, 5), "body")
    for i, (y, w) in enumerate(((33, 9), (27.5, 8), (22.5, 6))): m.box("mane", 0, y, 6.6, w, 5, 3, WOODB, rot=(-22, 0, 0))
    F = {**P, "k": "#1c2a14", "K": "#0f170b", "e": (AMB, True), "E": (HOT, True), "w": "#e6dfbe"}
    m.box("head", 0, 30, -9, 10, 10, 9, S, faces={"north": S.but(decal=art("north", (".LLLLLLLL.", "l.llllll.l", "..l.dd.l..", "DDDd..dDDD", "DDDDddDDDD", "KEeKddKeEK", "dKKdllDKKd", "d.d.DD.d.d", "..d.kk.d..", ".dddddddd."), F))}); m.box("head", 0, 34.6, -13.2, 10, 2, 1.4, S.but(decal=rows(1, 1, "#41652c")))
    m.box("head", 0, 27.6, -9.6, 11, 4, 9, S, faces={"north": S.but(decal=art("north", ("DKKKKKKKKKD", "DwKwwKwwKwD", "dDwDwwDwDDd", ".dddddddd.."), F))})
    for s, n in BOTH:
        m.box(n + "Arm", s * 14.5, 25, -1, 10, 10, 11, S.but(decal=on(SIDES, lambda c, o: (px(o, 1, 1, P["l"], c["w"] - 3, 3), px(o, 0, 8, P["D"], c["w"], 1), px(o, 2, 7, P["d"], c["w"] - 4, 1))))); m.box(n + "Arm", s * 15, 33.6, -1, 11, 3, 12, WOODB, rot=(0, 0, s * 8)); m.box(n + "Arm", s * 19, 28.6, -1, 3, 7, 10, WOODB, rot=(0, 0, s * 12)); m.box(n + "Arm", s * 14, 18, -1, 8, 8, 8, S)
        m.box(n + "Forearm", s * 14.4, 9, -1.6, 10, 12, 10, S.but(decal=chain(on(SIDES, lambda c, o: (px(o, 1, 1, P["l"], 3, 7), px(o, 6, 2, P["l"], 2, 6), px(o, 4, 1, P["d"], 1, 9))), vein(AMB, AMBL)))); m.box(n + "Forearm", s * 14.4, 11, -1.6, 11, 4, 11, WOODB); m.box(n + "Forearm", s * 14.4, 3, -2, 11, 7, 11, S.but(decal=chain(on("north", lambda c, o: [px(o, x, 2, P["D"], 1, 5) for x in (2, 5, 8)]), on(("east", "west"), lambda c, o: px(o, 0, 3, P["d"], 11, 1))))); m.box(n + "Forearm", s * 14.4, 5.4, -7.6, 11, 4, 2, WOODB); m.box(n + "Forearm", s * 9.6, 4.6, -5, 3, 4, 5, S)
        m.box(n + "Leg", s * 4.6, 7, 0, 7, 7, 8, T); m.box(n + "Shin", s * 4.6, 2, 0, 6, 6, 7, T.but(decal=torn(G_SKIN, 4))); m.box(n + "Shin", s * 4.6, 0, -1.4, 7, 3, 10, S.but(decal=on("north", lambda c, o: [px(o, x, 1, P["D"], 1, 2) for x in (2, 4)])))
    out.append(m)
    # Breach: an ordinary zombie losing an argument with its right arm.
    m = rig(Model("subject.zombie_wildtype", 1, (4.6, 3.8, 1.4)), 12, (0, 24, -1), (6, 23, 0), (6.5, 17, 0), (7, 4, -1), 2.4, 12); SK = "#6f9a72"; S = Mat(SK, noise=.55); PS = tone_pal(SK); SH = Mat("#29706f", torn(SK, 5), noise=.5); T = Mat(TROU, noise=.5, fold=.25); V, M_, C_ = Crystal("#5a2d9c", "#b889ff", MAG), Crystal("#d42b8a", "#ffb0dc", "#ffe0f2"), Crystal("#17a69a", "#b8fff4", "#eafffb")
    m.box("body", 0, 12, 0, 9, 12, 5, SH.but(decal=chain(torn(SK, 5), art("north", ("mm.......", "Vmmm.....", "MVmm.....", "tMVmm....", "VtMVm....", "MVtM.....", "mMVt.....", "mmMV.....", "mm.M....."), {**PS, "V": "#3a1c70", "M": (MAG, True), "t": (TEAL, True)})))); m.box("body", -4, 17, 0, 5, 8, 7, V); shard(m, "body", -3, 22, 3, 4, 11, M_, (-38, 0, -14)); shard(m, "body", 0, 21, 3, 3, 7, V, (-52, 0, -10))
    F = {**PS, "K": "#16201a", "v": "#5a2d9c", "V": "#3a1c70", "x": "#9a6be0", "M": (MAG, True), "W": ("#ffe0f2", True), "T": (TEAL, True), "w": "#e6dfbe"}
    m.box("head", 0, 24, 0, 8, 8, 8, S, faces={"north": S.but(decal=art("north", ("vvvMLLLL", "vxvMllll", "VvvMd.dl", "MMMKDDDd", "MWWMKKTK", "VMMVddKK", "VVMKwKwd", ".VMKKKKd"), F)), "west": S.but(decal=art("west", ("LLLvvvvv", "llMvxvvv", "..MMvvxv", ".d.MVvvv", "...dMVVv", "....dMVV", "......MV"), F)), "up": S.but(decal=on("up", lambda c, o: (px(o, 0, 0, F["v"], 3, 8), px(o, 3, 0, MAG, 1, 6, True))))}); m.box("head", .6, 22.6, -1, 6, 2, 7, S.but(decal=art("north", ("KKKKKK", "dwdwdd"), F))); shard(m, "head", -2.6, 31, -.6, 3, 9, M_, (-10, 0, -12)); shard(m, "head", -4, 29, 2, 3, 7, V, (-24, 0, -40)); shard(m, "head", -1, 31, 2.6, 2, 5, C_, (-34, 0, -4))
    m.box("rightArm", -8, 17, 0, 9, 9, 9, V); shard(m, "rightArm", -9, 24, 0, 5, 15, M_, (0, 0, -22)); shard(m, "rightArm", -12, 22, -1, 4, 11, V, (-14, 0, -52)); shard(m, "rightArm", -8, 24, 3, 4, 10, C_, (-36, 0, 8)); m.box("rightArm", -8, 14, 0, 6, 5, 6, S.but(decal=vein(MAG)))
    m.box("rightForearm", -8.4, 5, -.6, 11, 11, 11, V); m.box("rightForearm", -8.4, 13, -.6, 8, 3, 8, M_); shard(m, "rightForearm", -13, 9, 0, 4, 10, C_, (0, 0, -40)); [m.box("rightForearm", -8.4 + dx, -1.2 + abs(dx) * .1, dz, 3, 8, 3, M_, rot=(rx, 0, rz)) for dx, dz, rx, rz in ((-4, -4.4, -12, -8), (0, -5.4, -16, 0), (4, -4.4, -12, 8), (0, 3.6, 14, 0))]
    m.bone("bud", (-13, 33, 0), "body"); [m.box("bud", x, y, z, w, w + 1, w, q, rot=(20, 40, 30)) for x, y, z, w, q in ((-15, 32, -3, 2, C_), (-11, 37, 2, 2, M_), (-17, 27, 3, 2, V))]
    m.box("leftArm", 6.4, 17, 0, 4, 7, 4, SH.but(decal=torn(SK, 3))); m.box("leftForearm", 6.4, 10, 0, 4, 7, 4, S); [m.box("leftForearm", 5.2 + i * 1.2, 7.6, -1.2, 1, 3, 1, Mat("#2c3a2a")) for i in range(3)]
    for s, n in BOTH: m.box(n + "Leg", s * 2.3, 6, 0, 4.4, 6, 5, T); m.box(n + "Shin", s * 2.3, 0, 0, 4, 6, 4, T.but(decal=torn(SK, 4))); m.box(n + "Shin", s * 2.3, 0, -.8, 4.4, 2, 6, S)
    out.append(m)
    # Cinder: burnt black and lit from within. It will not last, and it knows.
    CH = "#33282a"; m = rig(Model("subject.zombie_daylily", 1, (3.6, 3.8, 1.4)), 12, (0, 24, -.5), (6, 23, 0), (6.4, 17.5, 0), (6.5, 11, -1), 2.2, 6); K = Mat(CH, noise=.6); CR = lambda n=1: Mat(CH, vein(FO, FY, n), noise=.6); PC = tone_pal(CH); B = {**PC, "r": (FC, True), "o": (FO, True), "y": (FY, True), "w": (FW, True), "s": tones("#1f5e5c")[2], "S": tones("#1f5e5c")[1]}
    m.box("body", 0, 12, 0, 9, 12, 5, K.but(decal=chain(art("north", ("ss......s", "sSo...rSs", "Ss.roor.S", "S.royyor.", ".roywwyor", ".roywwyor", "..royyor.", "r..roor.r", ".r..o..r.", "..rro.r..", "....or...", "...r.r..."), B), on("south", lambda c, o: (px(o, 0, 0, B["s"], 9, 7), px(o, 4, 2, FO, 1, 9, True), px(o, 3, 5, FO, 1, 3, True)))))); m.box("body", 0, 21, 0, 11, 3, 6, K)
    m.box("head", 0, 24, 0, 8, 8, 8, K, faces={"north": K.but(decal=art("north", ("LdLLLLdL", ".llr..l.", "dDDrdDDd", "DyyDDyyD", "DywdDwyD", "..Drr.D.", ".oyyyyo.", "..owwo.."), B))}); m.bone("flame", (0, 31, 1), "head")
    for x, z, w, h, r in ((0, -1, 5, 11, (-12, 0, 0)), (-3, 0, 4, 8, (-14, 0, 16)), (3, 0, 4, 9, (-14, 0, -16)), (-1.6, 3, 4, 10, (-34, 0, 6)), (2, 3, 4, 8, (-38, 0, -8)), (0, 4, 4, 7, (-60, 0, 0))): tongue(m, "flame", x, 30.4, z, w, h, r)
    for s, n in BOTH:
        m.box(n + "Arm", s * 6.6, 17, 0, 4.6, 7, 5, CR()); tongue(m, n + "Arm", s * 7, 23, 1, 4, 6, (-20, 0, s * 30)); m.box(n + "Forearm", s * 6.6, 11, 0, 5, 7, 5, Flame(0, .72)); m.bone(n + "Flame", (s * 6.6, 14, 1), n + "Forearm"); [tongue(m, n + "Flame", s * 6.6 + dx, 14, 1.6, 3, h, (-64, 0, dx * 14)) for dx, h in ((-1, 7), (1.4, 9))]; m.box(n + "Forearm", s * 6.6, 9.6, -.4, 4, 2, 4, Flame(0, .3))
        m.box(n + "Leg", s * 2.3, 6, 0, 4.4, 6, 5, Mat("#2a2748", noise=.5, fold=.3)); m.box(n + "Shin", s * 2.3, 0, 0, 4, 6, 4, CR()); m.box(n + "Shin", s * 2.3, 0, -.6, 4.4, 1.6, 5.4, K)
    out.append(m); return out

# ---- wolves --------------------------------------------------------------------------------------------------------
def quad(m, y, front, back, neck, nose, x=3.4, xb=3):
    m.bone("root", (0, 0, 0)).bone("body", (0, y, 0), "root").bone("head", neck, "body").bone("jaw", (0, neck[1] - 2, nose), "head").bone("tail", (0, y + 7, back + 4), "body")
    for n, a, z in (("legFR", -x, front), ("legFL", x, front), ("legBR", -xb, back), ("legBL", xb, back)): m.bone(n, (a, y + 2, z), "root").bone(n + "2", (a, y * .5, z), n)
    return m
def wolves():
    out = []
    # Direhide: the size of a horse, deep in the chest and tucked at the waist, amber burning under the skin of its shoulders.
    m = quad(Model("subject.wolf_perennial", 1, (6, 4.2, 1.5)), 15, -8, 13, (0, 27, -11), -19, 4.4, 4); D, GR, PL, UN = "#2f2f38", "#64636c", "#d6cab2", "#a79d8c"; F = Fur(GR, UN, 6, D); DK = Fur(D, None, 6); PP = {**tone_pal(PL), "k": "#17151b", "K": "#0c0b0e", "e": (AMB, True), "E": (HOT, True), "g": tones(GR)[2], "h": tones(GR)[1], "D": tones(D)[2], "p": tones(PL)[2], "P": tones(PL)[3], "q": tones(PL)[1]}
    GLOW = on(("east", "west"), lambda c, o: [px(o, x if c["face"] == "west" else c["w"] - 1 - x, y, AMBL if (x + y) % 4 == 0 else AMB, 1, 1, True) for x, y in ((2, 5), (3, 6), (3, 7), (4, 8), (5, 8), (6, 9), (6, 10), (7, 11), (3, 9), (2, 10), (2, 11), (8, 7), (7, 8), (9, 6), (9, 5))])
    m.box("body", 0, 14, -4, 12, 14, 12, F.but(decal=GLOW)); m.box("body", 0, 14, -8.6, 14, 16, 7, Fur("#4e4d57", PL, 6, D)); m.box("body", 0, 12, -9.6, 8, 5, 5, Fur(PL, None, 6)); m.box("body", 0, 28, -4.6, 8, 3, 13, DK, rot=(9, 0, 0)); m.box("body", 0, 17.6, 6.4, 8.6, 9, 11, F); m.box("body", 0, 16, 13.4, 11, 11, 8, F)
    for i, (z, w, h) in enumerate(((-9, 8, 5), (-3.4, 7, 5), (2, 6, 4))): m.box("body", 0, 29 - i * .9, z, w, h, 3, WOODB, rot=(-40, 0, 0))
    m.box("head", 0, 23, -15, 10, 9, 8, F, faces={"north": F.but(decal=art("north", ("DDDDhhDDDD", "gDDDhhDDDg", "KDDDhhDDDK", "KKKDhhDKKK", "KEeKhhKeEK", "pKKPggPKKp", "ppPPhhPPpp", "qppppppppq", "qqppppppqq"), PP))}); m.box("head", 0, 28.4, -19.4, 10, 2, 1.8, DK); [m.box("head", s * 5.6, 21.6, -13, 2.4, 8, 6, Fur(PL, None, 6), rot=(0, 0, s * -8)) for s in (-1, 1)]
    m.box("head", 0, 23.8, -22.8, 6, 4.6, 8, Mat(PL, art("up", ("KKKK", "DDDD", "gDDg", "gDDg", "gDDg", "gggg", "gggg", "gggg"), PP, 1), noise=.4), faces={"north": Mat(PL, art("north", ("pKKKKp", "PKkkKP", "ppKKpp", "qqKKqq", "qqqqqq"), PP), noise=.3)}); [m.box("head", s * 2.2, 22, -25.8 + i * 3.4, 1, 2.4, 1, Mat("#fff6df", noise=0)) for s in (-1, 1) for i in range(2)]
    m.box("jaw", 0, 20.8, -21.8, 5, 2.4, 8, Mat(PL, on("up", lambda c, o: (px(o, 0, 0, "#5a1c22", 5, 8), px(o, 1, 1, "#d0525a", 3, 6))), noise=.4)); [m.box("jaw", s * 1.9, 22.8, -25, 1, 2, 1, Mat("#fff6df", noise=0)) for s in (-1, 1)]
    for s in (-1, 1): m.box("head", s * 3.5, 31.4, -15, 3, 4, 2, DK, faces={"north": DK.but(decal=art("north", ("DhD", "hph", "hph", "hph"), PP))}, rot=(6, 0, s * 8)); m.box("head", s * 4, 35, -15.4, 1.6, 2.4, 1.6, DK, rot=(6, 0, s * 8))
    for s, a in ((-1, "R"), (1, "L")):
        m.box("legF" + a, s * 4.6, 9, -7.6, 5, 9, 7, F); m.box("legF" + a + "2", s * 4.6, 1, -8, 3.8, 9, 4, Fur(UN, None, 6)); m.box("legF" + a + "2", s * 4.6, 0, -9.4, 5, 2.4, 7, Mat(UN, on("north", lambda c, o: [px(o, x, 1, "#17151b", 1, 1) for x in (0, 2, 4)]), noise=.4))
        m.box("legB" + a, s * 4.4, 10, 13, 4.8, 10, 8, F); m.box("legB" + a + "2", s * 4.4, 5.6, 15, 3.4, 6, 4, Fur(UN, None, 6), rot=(-20, 0, 0)); m.box("legB" + a + "2", s * 4.4, 1, 14.8, 3, 6, 3, Fur(UN, None, 6)); m.box("legB" + a + "2", s * 4.4, 0, 13.4, 4.4, 2.2, 6.4, Mat(UN, on("north", lambda c, o: [px(o, x, 1, "#17151b", 1, 1) for x in (0, 2)]), noise=.4))
    P0 = (0, 24, 16); m.cube("tail", (-2, 20, 15.4), (4, 4, 7), F, rot=(-50, 0, 0), pivot=P0); m.cube("tail", (-3, 19.4, 21), (6, 6, 9), Fur(GR, PL, 6, D), rot=(-50, 0, 0), pivot=P0); m.cube("tail", (-2, 20.4, 29.6), (4, 4, 4), DK, rot=(-50, 0, 0), pivot=P0); out.append(m)
    # Splitback: lean, black, crystal hackles as long as its legs.
    m = quad(Model("subject.wolf_wildtype", 1, (5.4, 3.6, 1.3)), 11, -6, 10, (0, 19, -9), -15, 3, 2.8); N, NL = "#221d36", "#4a3f78"; F = Fur("#2c2548", NL, 6, "#171326"); m.bone("tail2", (0, 18, 14), "body"); V, M_, C_ = Crystal("#5a2d9c", "#b889ff", MAG), Crystal("#d42b8a", "#ffb0dc", "#ffe0f2"), Crystal("#17a69a", "#b8fff4", "#eafffb"); PN = {**tone_pal("#2c2548"), "K": "#0b0912", "M": (MAG, True), "W": ("#ffe0f2", True), "n": NL}
    m.box("body", 0, 11, -4, 8.6, 10, 11, F.but(decal=on(("east", "west"), lambda c, o: vein(MAG, "#ffd0ea", 2)(c, o)))); m.box("body", 0, 10.6, -7, 9.6, 11.4, 6, F); m.box("body", 0, 13.6, 4, 6, 6, 8, F); m.box("body", 0, 12.4, 10, 7.4, 7.6, 6, F.but(decal=on(("east", "west"), lambda c, o: vein(TEAL, "#e0fffb")(c, o))))
    for z, w, h, q, a, b in ((-8, 4, 13, M_, -30, 0), (-4, 5, 16, V, -36, 0), (.6, 4, 12, C_, -40, 0), (4.6, 4, 10, M_, -42, 0), (8.6, 3, 7, V, -44, 0)): shard(m, "body", b, 18.4 if abs(z - 4) > 3 else 17.4, z, w, h, q, (a, 0, 0))
    for s in (-1, 1): shard(m, "body", s * 4, 18, -6, 3, 9, V if s > 0 else C_, (-26, 0, s * 44)); shard(m, "body", s * 3.4, 18, -1, 3, 7, M_ if s > 0 else V, (-34, 0, s * 46))
    m.box("head", 0, 16, -12, 7.4, 7, 7, F, faces={"north": F.but(decal=art("north", ("KmmnnmK", "mKmnnKm"[:7], "KKKmKKK", "WMMKMMW", "KKMmMKK", "mnnmnnm", "KmmmmmK"), PN))}); m.box("head", 0, 17, -18, 4.4, 3.4, 7, F, faces={"north": F.but(decal=art("north", ("KKKK", "KKKK", "mKKm"), PN))}); [m.box("head", s * 1.7, 15.6, -20.6 + i * 2.4, .8, 2, .8, Mat("#ffd0ea", glow=True, noise=0)) for s in (-1, 1) for i in range(3)]; m.box("jaw", 0, 13.4, -17.4, 4, 2, 7, F.but(decal=on("up", lambda c, o: (px(o, 0, 0, MAG, 4, 7, True), px(o, 1, 1, "#ffd0ea", 2, 5, True))))); [shard(m, "head", s * 2.6, 22, -10.4, 3, 7, M_ if s < 0 else C_, (-28, 0, s * 14)) for s in (-1, 1)]
    for s, a in ((-1, "R"), (1, "L")):
        m.box("legF" + a, s * 3.6, 6, -6, 3.8, 8, 5, F); m.box("legF" + a + "2", s * 3.6, 1, -6, 2.8, 6, 3, Fur(NL, None, 6)); m.box("legB" + a, s * 3.2, 6, 10, 4, 8, 6, F); m.box("legB" + a + "2", s * 3.2, 1, 11.4, 2.8, 6, 3, Fur(NL, None, 6)); [(m.box(f"leg{q}{a}2", s * x, 0, z, 4, 2, 5, Mat(N, noise=.4)), [m.box(f"leg{q}{a}2", s * x + dx, 0, z - 3, 1, 1.6, 2, M_ if s < 0 else C_) for dx in (-1.4, 0, 1.4)]) for q, x, z in (("F", 3.6, -7), ("B", 3.2, 10.4))]
    for b, s, q in (("tail", -1, M_), ("tail2", 1, C_)): r = (18, s * 20, 0); p = (0, 18, 13); m.cube(b, (s * 1.4 - 1.5, 16.6, 12), (3, 3, 7), F, rot=r, pivot=p); m.cube(b, (s * 1.4 - 1, 17, 19), (2, 2, 6), F, rot=r, pivot=p); m.cube(b, (s * 1.4 - 2, 16, 24.6), (4, 4, 4), q, rot=r, pivot=p); m.cube(b, (s * 1.4 - 1, 17, 28.4), (2, 2, 5), q, rot=r, pivot=p)
    out.append(m)
    # Emberhound: coal-black muzzle and legs, everything above the shoulder on fire.
    m = quad(Model("subject.wolf_daylily", 1, (4.6, 3, 1.1)), 10, -6, 8, (0, 17, -8), -14, 3, 2.8); RU, CO = "#c9532c", "#2f2327"; F = Fur(RU, "#f0a45a", 6, "#8e2f22"); L_ = Fur(CO, None, 6); PE = {**tone_pal(RU), "K": "#1b1316", "c": tones(CO)[2], "C": tones(CO)[3], "Y": (FY, True), "W": (FW, True)}
    m.box("body", 0, 9, -3.6, 9, 10, 10, F); m.box("body", 0, 11, 4.6, 7, 7, 9, F.but(decal=on(("east", "west"), lambda c, o: vein(FY, FW)(c, o)))); m.box("body", 0, 8, -6.6, 7, 4, 4, Fur("#f0a45a", None, 6)); m.bone("ruff", (0, 14, -6), "body")
    for x, y, z, w, h, r in ((0, 17, -6, 6, 12, (-34, 0, 0)), (-3.4, 16, -6, 5, 11, (-36, 0, -30)), (3.4, 16, -6, 5, 11, (-36, 0, 30)), (-4.4, 12.6, -5.4, 4, 9, (-50, 0, -66)), (4.4, 12.6, -5.4, 4, 9, (-50, 0, 66)), (0, 17.6, -1.4, 5, 10, (-48, 0, 0)), (0, 17.4, 3, 4, 7, (-54, 0, 0))): tongue(m, "ruff", x, y, z, w, h, r)
    m.box("ruff", 0, 9.6, -7.4, 10, 11, 3, Flame(.1, .7)); m.box("head", 0, 13.6, -11, 7.4, 7, 6.6, F, faces={"north": F.but(decal=art("north", ("dmmllmd", "mdmllmd", "KKKmKKK", "WYKmKYW", "KKmCmKK", "cCCCCCc", "ccCCCcc"), PE))}); m.box("head", 0, 14.2, -16.6, 4.4, 3.4, 6, L_, faces={"north": L_.but(decal=art("north", ("KKKK", "KKKK", "cKKc"), PE))}); [m.box("head", s * 1.6, 12.9, -18.6 + i * 2.6, .8, 1.8, .8, Mat("#fff6df", noise=0)) for s in (-1, 1) for i in range(2)]; m.box("jaw", 0, 11.6, -16, 4, 1.8, 6, L_.but(decal=on("up", lambda c, o: (px(o, 0, 0, FO, 4, 6, True), px(o, 1, 1, FW, 2, 4, True)))))
    for s in (-1, 1): m.box("head", s * 2.6, 20, -10, 2.4, 4, 1.8, F, faces={"north": F.but(decal=art("north", ("cc", "Yc", "Yc", "YY"), PE))}, rot=(-10, 0, s * 12))
    for s, a in ((-1, "R"), (1, "L")): m.box("legF" + a, s * 3.4, 5.6, -6, 3.6, 7, 4.6, F); m.box("legF" + a + "2", s * 3.4, 0, -6, 3, 6.6, 3, L_); m.box("legB" + a, s * 3, 5.6, 8, 3.8, 7, 5.6, F); m.box("legB" + a + "2", s * 3, 0, 9, 3, 6.6, 3, L_); [(m.box(f"leg{q}{a}2", s * x, 0, z, 3.8, 2, 5, L_.but(decal=on("north", lambda c, o: [px(o, i, 1, FO, 1, 1, True) for i in (0, 2)])))) for q, x, z in (("F", 3.4, -7), ("B", 3, 8))]
    m.cube("tail", (-1.5, 14.6, 11), (3, 3, 5), F, rot=(24, 0, 0), pivot=(0, 16, 12)); [tongue(m, "tail", x, 17, 15.4, w, h, r) for x, w, h, r in ((0, 5, 13, (-52, 0, 0)), (-1.6, 4, 9, (-66, 0, -24)), (1.6, 4, 10, (-60, 0, 24)))]; out.append(m); return out

# ---- skeletons -----------------------------------------------------------------------------------------------------
BONE = "#ddd8c6"; BT = tones(BONE)
def limb(c, o):
    if c["face"] in SIDES and c["h"] > 3: w, h = c["w"], c["h"]; px(o, 0, 0, BT[4], w, 1); px(o, 0, 1, BT[3], 1, h - 2); px(o, w - 1, 1, BT[1], 1, h - 2); px(o, 0, h - 1, BT[1], w, 1)
B_ = Mat(BONE, limb, noise=.3); BB = Mat(BONE, plate=True, noise=.35)
def cage(m, y, w, h, d, core, spine=True):
    """Real gaps between the ribs, with the lit core behind them."""
    def ribs(c, o):
        W, H_, f = c["w"], c["h"], c["face"]
        if f in SIDES:
            for j in range(1, H_, 3): o[j:j + 1] = 0
            for j in range(0, H_, 3): px(o, 0, j, BT[3], W, 1); j + 2 < H_ and px(o, 0, j + 2, BT[2], W, 1)
            for j in range(1, H_, 3): f in ("north", "south") and px(o, W // 2 - 1, j, BT[2], 2, 1); px(o, 0, j, BT[1], 1, 1); px(o, W - 1, j, BT[1], 1, 1)
            if f == "north": px(o, W // 2 - 1, 0, BT[4], 2, H_); [px(o, W // 2 - 1, j, BT[2], 2, 1) for j in range(1, H_, 3)]
    m.box("body", 0, y, 0, w, h, d, Mat(BONE, ribs, noise=.2)); m.box("core", 0, y + 1, 0, w - 2, h - 2, d - 2, core)
def skull(m, y, z, eye, w=8, art_=None, horn=None):
    P = {"K": "#1d1918", "k": "#3b3431", "e": (eye, True), "W": ("#fff8e8", True), "D": BT[0], "d": BT[1], "l": BT[3], "L": BT[4]}
    m.box("head", 0, y, z, 8, 7, 8, BB, faces={"north": Mat(BONE, art("north", art_ or (".LLLLLL.", "LllllllL", "dDDddDDd", "KKKddKKK", "KeKddKeK", "dKKKKKKd", ".ddKKdd."), P), noise=.25)}); m.box("head", 0, y - 2.6, z - .6, 6.4, 3, 6.4, BB, faces={"north": Mat(BONE, art("north", ("LKLKLK", "LdLdLd", "dddddd"), P), noise=.2)}); m.box("head", 0, y + 3.8, z - 4.2, 8, 1.6, 1.2, BB)
def skeletons():
    out = []; AM = Mat("#e8871a", on(SIDES + ("up",), lambda c, o: (px(o, 0, 0, AMBL, c["w"], 1, True), c["w"] > 3 and c["h"] > 3 and (px(o, 1, 1, "#ffb63c", max(1, c["w"] // 2), max(1, c["h"] // 2)), px(o, 1, 1, HOT, 2, 1, True)))), plate=True, noise=.4)
    # Longwatch: broad, armoured in amber, with a bow taller than you are.
    m = rig(Model("subject.skeleton_perennial", 1, (4.6, 4, 1.4)), 13, (0, 27, -1), (7.4, 25, 0), (7.8, 18.5, 0), (8, 12, -1), 3, 6); m.bone("core", (0, 21, 0), "body"); cage(m, 17, 12, 10, 8, Mat(AMB, noise=.6, glow=True)); m.box("body", 0, 12, 0, 3, 6, 3, B_); m.box("body", 0, 11.4, 0, 10, 3, 6, WOODB); m.box("body", 0, 4.6, -3, 6, 8, 1, Mat("#7a2f1c", hem(3), fold=.6)); m.box("body", 0, 4.6, 3, 7, 8, 1, Mat("#7a2f1c", hem(3), fold=.6)); m.box("body", 0, 25.6, 0, 13, 3, 9, AM)
    skull(m, 30, -1, AMBL); m.box("head", 0, 34, -1, 9.4, 4, 9.4, AM); m.box("head", 0, 37.6, 0, 2, 3, 9, AM); [m.box("head", s * 4.8, 29.6, .4, 1.2, 5, 6.4, AM) for s in (-1, 1)]; m.box("head", 0, 30, 4, 9, 5, 1.2, AM)
    for s, n in BOTH:
        m.box(n + "Arm", s * 8.6, 24, 0, 7, 5, 8, AM); m.box(n + "Arm", s * 9.6, 21.6, 0, 5, 3, 7, AM); m.box(n + "Arm", s * 8, 18, 0, 3, 7, 3, B_); m.box(n + "Forearm", s * 8, 12, 0, 3, 7, 3, B_); m.box(n + "Forearm", s * 8, 13, 0, 5, 4, 5, AM); m.box(n + "Forearm", s * 8, 10.4, -.4, 3.6, 2.4, 4, BB)
        m.box(n + "Leg", s * 3, 6, 0, 3, 7, 3, B_); m.box(n + "Leg", s * 3.2, 9, 0, 5, 3, 5, WOODB); m.box(n + "Shin", s * 3, 1, 0, 3, 6, 3, B_); m.box(n + "Shin", s * 3, 4, -.6, 5, 4, 5, AM); m.box(n + "Shin", s * 3, 0, -1, 4, 2, 6, BB)
    m.box("body", 3, 16, 5.6, 5, 11, 4, WOODB, rot=(0, 0, 16)); [m.box("body", 5 + dx, 26, 5.6 + dz, 1, 4, 1, AM, rot=(0, 0, 16)) for dx, dz in ((-1.4, -.8), (.2, .8), (1.6, -.4))]
    # The bow lies across the hand, so raising the arm to aim stands it upright.
    m.box("leftItem", 8, 10.6, 0, 2, 2, 8, WOODB)
    for k in (-1, 1): m.cube("leftItem", (7.1, 10.7, 4 if k > 0 else -12), (1.8, 1.8, 8), AM, rot=(k * 22, 0, 0), pivot=(8, 11.6, k * 4)); m.cube("leftItem", (7.4, 13.4, 11 if k > 0 else -16), (1.2, 1.4, 5), AM, rot=(k * 58, 0, 0), pivot=(8, 14, k * 11.4))
    m.box("leftItem", 8, 17.4, 0, .4, .4, 27, Mat("#fff3cf", glow=True, noise=0)); out.append(m)
    # Fourblade: four arms, each ending in a grown blade.
    m = rig(Model("subject.skeleton_wildtype", 1, (5, 4, 1.4)), 14, (0, 28, -1), (6.6, 26.5, 0), (7.4, 20, 0), (7.6, 13, -1), 2.6, 9); m.bone("core", (0, 22, 0), "body"); V, M_, C_ = Crystal("#5a2d9c", "#b889ff", MAG), Crystal("#d42b8a", "#ffb0dc", "#ffe0f2"), Crystal("#17a69a", "#b8fff4", "#eafffb"); cage(m, 18, 10, 10, 7, Mat("#5a1c80", vein(MAG, "#ffd0ea", 3), noise=.5)); m.box("body", 0, 13, 0, 3, 6, 3, B_); m.box("body", 0, 12.4, 0, 8, 3, 5, BB); RB = Mat("#2f2150", hem(4), fold=.6); m.box("body", 0, 3.6, -2.6, 6, 10, 1, RB); m.box("body", 0, 2.6, 2.6, 8, 11, 1, RB)
    skull(m, 31, -1, MAG)
    for s, n, q in ((-1, "right", M_), (1, "left", C_)):
        shard(m, "head", s * 3.4, 36, -1.6, 4, 12, q, (-16, 0, s * 34)); shard(m, "body", s * 5, 27, 1.6, 4, 9, V, (-30, 0, s * 40)); m.bone(n + "Arm2", (s * 5, 21, 1.6), "body", rot=[-9, 0, 0]).bone(n + "Forearm2", (s * 8, 17.4, 1.6), n + "Arm2")
        m.box(n + "Arm", s * 7.4, 24, 0, 5, 4, 5, V); m.box(n + "Arm", s * 7.4, 19.4, 0, 2.6, 6, 2.6, B_); m.box(n + "Forearm", s * 7.4, 13, 0, 2.6, 7, 2.6, B_); m.box(n + "Forearm", s * 7.4, 12, 0, 4, 3, 4, V)
        for b, x, y, z, k in ((n + "Forearm", s * 7.4, 12, 0, 1), (n + "Forearm2", s * 8.6, 10.6, 1.6, .85)):
            for w, h, y0, dz, r in ((4, 7, 6, 0, -10), (3.4, 7, 11.6, -1.2, -20), (2, 5, 15.6, -3.4, -30)): m.cube(b, (x - .7, y - y0 * k, z + dz * k - w / 2), (1.4, h * k, w), q, rot=(r, 0, 0), pivot=(x, y - y0 * k + h * k, z + dz * k))
        m.cube(n + "Arm2", (s * 5 - (0 if s > 0 else 5), 18, .4), (5, 2.6, 2.6), B_, rot=(0, 0, s * -24), pivot=(s * 5, 20, 1.6)); m.box(n + "Forearm2", s * 8.6, 10.6, 1.6, 2.4, 7, 2.4, B_)
        m.box(n + "Leg", s * 2.6, 7, 0, 2.6, 7, 2.6, B_); m.box(n + "Shin", s * 2.6, 1, 0, 2.6, 7, 2.6, B_); m.box(n + "Shin", s * 2.6, 0, -1, 3.4, 1.6, 5, BB); shard(m, n + "Shin", s * 2.6, 6, -1.6, 2, 5, V, (24, 0, 0))
    out.append(m)
    # Pyre: a burning skull in a scorched hood.
    m = rig(Model("subject.skeleton_daylily", 1, (3.6, 4, 1.4)), 13, (0, 26, -1), (6, 24.5, 0), (6.4, 18, 0), (6.6, 12, -1), 2.4, 8); m.bone("core", (0, 20, 0), "body"); cage(m, 16, 9, 9, 6, Flame(0, .8)); m.box("body", 0, 12, 0, 3, 5, 3, B_); m.box("body", 0, 11.4, 0, 8, 2.6, 5, BB); CL = Mat("#3a2630", chain(hem(5), rows(0, 1, "#5a3a40")), fold=.7); EM = lambda k: Mat("#3a2630", chain(hem(k), on(SIDES, lambda c, o: [px(o, x, c["h"] - 1 - int(v), FO if x % 2 else FY, 1, 1, True) for x, v in enumerate(rng((c["key"], "h")).integers(0, k, c["w"])) if o[c["h"] - 1 - int(v), x, 3] > 0])), fold=.7)
    m.box("body", 0, 23, .6, 13, 4, 8, CL.but(decal=None)); m.box("body", 0, 6, 4.4, 13, 19, 1, EM(6), rot=(8, 0, 0), pivot=(0, 25, 4.4)); [m.box("body", s * 5.6, 12, 1.4, 1, 13, 6, EM(5), rot=(0, 0, s * 6), pivot=(s * 5.6, 25, 1)) for s in (-1, 1)]; m.box("body", 0, 4, -2.6, 5, 9, 1, EM(4))
    skull(m, 29, -1, FW, art_=(".LLLLLL.", "LllllllL", "dDDddDDd", "KeKddKeK", "KWKddKWK", "dKKeeKKd", ".ddKKdd.")); m.bone("flame", (0, 34, 0), "head")
    for x, z, w, h, r in ((0, -2.6, 5, 9, (-10, 0, 0)), (-3, -1, 4, 9, (-12, 0, 14)), (3, -1, 4, 10, (-12, 0, -14)), (0, 1.6, 6, 13, (-26, 0, 0)), (-2.4, 3, 4, 9, (-46, 0, 10)), (2.4, 3, 4, 8, (-46, 0, -10))): tongue(m, "flame", x, 34.6, z, w, h, r)
    [m.box("head", s * 4.8, 27, 1, 1.4, 9, 7, CL.but(decal=None)) for s in (-1, 1)]; m.box("head", 0, 27, 4.4, 10, 9, 1.4, CL.but(decal=None))
    for s, n in BOTH:
        m.box(n + "Arm", s * 6.8, 18, 0, 2.6, 7, 2.6, B_); m.box(n + "Arm", s * 6.8, 19, 0, 4.4, 6, 4.6, EM(3)); m.box(n + "Forearm", s * 6.8, 12, 0, 2.6, 7, 2.6, B_); m.box(n + "Forearm", s * 6.8, 10.6, -.6, 3.6, 3, 3.6, B_); m.bone(n + "Flame", (s * 6.8, 11, 0), n + "Forearm"); [tongue(m, n + "Flame", s * 6.8 + dx, 11, dz, 3, h, r) for dx, dz, h, r in ((0, 0, 9, (-30, 0, 0)), (-1.4, 1, 7, (-54, 0, 20)), (1.4, 1, 7, (-54, 0, -20)))]
        m.box(n + "Leg", s * 2.4, 6, 0, 2.6, 7, 2.6, B_); m.box(n + "Shin", s * 2.4, 1, 0, 2.6, 6, 2.6, B_); m.box(n + "Shin", s * 2.4, 0, -1, 3.4, 1.6, 5, BB)
    out.append(m); return out

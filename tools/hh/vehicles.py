"""Vehicles as real entity models: round wheels that turn, raked glass you can see through, seats, lights.
1 unit = 1/16 block, so a cab is about five blocks long. Front is -z. Shapes follow photographs of the ordinary types; no maker's badge or real operator's livery."""
import math
from .cast import *
from .cast import Mat, chain, on, tones, SIDES
from . import model


F5 = {"0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711", "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717", "A": "25755", "B": "65656", "C": "34443", "D": "65556", "E": "74647", "F": "74644", "G": "34553", "H": "55755", "I": "72227", "J": "11152", "K": "55655", "L": "44447", "M": "57755", "N": "65555", "O": "25552", "P": "65644", "Q": "25573", "R": "65655", "S": "34216", "T": "72222", "U": "55557", "V": "55552", "W": "55775", "X": "55255", "Y": "55222", "Z": "71247", "&": "25253", "-": "00700", ".": "00002", "$": "36763", "'": "22000", "+": "02720", "!": "22202", "/": "11244"}
def text(o, s, x, y, col, k=1, glow=False):
    """5-pixel-high lettering shared by vehicles and shop signs."""
    for ch in s:
        if ch in F5:
            for j, v in enumerate(F5[ch]):
                for i in range(3):
                    if int(v) >> (2 - i) & 1: px(o, x + i * k, y + j * k, col, k, k, glow)
        x += (2 if ch == " " else 4) * k
def width(s, k=1): return sum(2 if c == " " else 4 for c in s) * k - k
RUB, CHR, DK, GL = Mat("#24242a", noise=.4), Mat("#b9bfc6", plate=True, noise=.3), Mat("#2b2b33", noise=.3), Mat("#7fb0c4", on(("north", "south", "east", "west"), lambda c, o: [px(o, (c["h"] - y) // 2 + k, y, "#d8f0f6", 2, 1, a=120) for y in range(c["h"]) for k in (3, 15, 40, 80)]), noise=0, alpha=88)
LAMP, TAIL, AMBR = Mat("#fff4d0", glow=True, noise=0), Mat("#ff2a22", glow=True, noise=0), Mat("#ff9a22", glow=True, noise=0)
class Van:
    def __init__(s, name, L, W, bounds, wheel=13): s.m = Model("vehicle." + name, 1, bounds); s.L, s.W, s.r = L, W, wheel; m = s.m; m.bone("root", (0, 0, 0)).bone("body", (0, wheel / 2, 0), "root").bone("glass", (0, wheel / 2, 0), "body")
    def wheels(s, zs, tw=5, dual=()):
        m, r = s.m, s.r
        for i, z in enumerate(zs):
            for sx, n in ((-1, "R"), (1, "L")):
                b = f"wheel{i}{n}"; steer = i == 0; w = tw * (1.8 if i in dual else 1); x = sx * (s.W / 2 - w / 2 + .4); p = (x, r / 2, z)
                if steer: m.bone(f"steer{n}", p, "root")
                m.bone(b, p, f"steer{n}" if steer else "root")
                for k in range(4): m.cube(b, (x - (w - k * .06) / 2, 0, z - r * .207), (w - k * .06, r, r * .414), RUB, rot=(k * 45, 0, 0), pivot=p)
                for k in range(2): m.cube(b, (x + sx * (w / 2 + .1 + k * .04) - .3, r * .5 - r * .13, z - r * .3), (.6, r * .26, r * .6), CHR, rot=(k * 90 + 22, 0, 0), pivot=p)
                m.cube(b, (x + sx * (w / 2 + .2) - .3, r * .5 - r * .16, z - r * .16), (.6, r * .32, r * .32), Mat("#7e858d", noise=0), pivot=p, rot=(22, 0, 0)); m.cube(b, (x + sx * (w / 2 + .3) - .3, r * .5 - r * .07, z - r * .07), (.6, r * .14, r * .14), Mat("#e4e8ec", noise=0), pivot=p, rot=(22, 0, 0))
        return s
    def arch(s, zs, y0):
        """Dark wheel arches painted on the flanks of a box that starts at height y0."""
        def d(c, o):
            if c["face"] not in ("east", "west"): return
            L, h = c["w"], c["h"]; k = c["size"][2]
            for z in zs:
                for X in range(L):
                    q = X + .5 - L / 2; q = q if c["face"] == "west" else -q      # west runs front to back
                    for Y in range(h):
                        d2 = math.hypot(q - z, (y0 + h - Y - .5) - s.r / 2)
                        if d2 < s.r / 2 + 1.6: px(o, X, Y, "#17171b")
                        elif d2 < s.r / 2 + 2.6: px(o, X, Y, tones(s.paint)[1])
        return d
    def side(s, fn):
        """Paints both flanks with z measured from the front, so lettering reads correctly on each side."""
        def d(c, o):
            if c["face"] in ("east", "west"): fn(o, c["w"], c["h"], c["face"] == "west")
        return d
    def raked(s, bone, w, y0, z0, y1, z1, t, mat, x=0):
        h = math.hypot(y1 - y0, z1 - z0); a = -math.degrees(math.atan2(z1 - z0, y1 - y0)); s.m.cube(bone, (x - w / 2, y0, z0 - t / 2), (w, round(h, 1), t), mat, rot=(round(a, 2), 0, 0), pivot=(x, y0, z0))
def car(name, paint, zs=(-24, 25), L=80, W=32, roof=31, cab=(-13, 27), rake=(11, 8), trunk=19, decal=None, extra=None, tall=0):
    v = Van(name, L, W, (6, 3, 1)); v.paint = paint; m = v.m; P = Mat(paint, noise=.18, plate=True); f, b = -L / 2, L / 2; z0, z1 = cab; y = 19; hood = 17.6
    def flank(o, w, h, front):
        X = lambda z: int((z - f) / L * w) if front else int(w - (z - f) / L * w)
        for z in (z0 + 4, (z0 + z1) / 2 + 1, z1 - 4): px(o, X(z), 0, tones(paint)[0], 1, h)
        for z in (z0 + 14, z1 - 9): px(o, X(z) - 1, 1, tones(paint)[4], 3, 1)
        px(o, 0, 3, tones(paint)[3], w, 1)
        if decal: decal(o, w, h, front, X)
    m.box("body", 0, 5, 0, W - 1, 5, L - 3, Mat("#2b2b33", v.arch(zs, 5), noise=.2)); m.box("body", 0, 8.4, 0, W, 9.2, L, P.but(decal=chain(v.side(flank), v.arch(zs, 8.4)))); m.box("body", 0, 17.4, (z0 + z1) / 2 + 1, W - 1, 1.6, z1 - z0 + 6, P.but(decal=on("up", lambda c, o: px(o, 2, 3, "#26262c", c["w"] - 4, c["h"] - 6))))
    m.box("body", 0, 17.2, (f + z0) / 2 + .5, W - 3, 1.4, z0 - f - 2, P.but(decal=on("up", lambda c, o: (px(o, 5, 0, tones(paint)[1], 1, c["h"]), px(o, c["w"] - 6, 0, tones(paint)[1], 1, c["h"]))))); m.box("body", 0, 17.2, (b + z1) / 2 + 1, W - 3, trunk - 17.2, b - z1 - 3, P)
    # nose and tail
    m.box("body", 0, 6, f - .6, W + .6, 5, 3, Mat("#33333b", plate=True, noise=.2)); m.box("body", 0, 6, b + .6, W + .6, 5, 3, Mat("#33333b", plate=True, noise=.2)); m.box("body", 0, 11.6, f - .5, W - 16, 4.4, 1.4, CHR.but(decal=on("north", lambda c, o: [px(o, 1, j, "#1c1c22", c["w"] - 2, 1) for j in (1, 3)])))
    for sx in (-1, 1): m.box("body", sx * (W / 2 - 4.4), 11.8, f - .4, 7, 4, 1.6, LAMP.but(decal=on("north", lambda c, o: (px(o, 0, 3, "#ffb04a", c["w"], 1, True), px(o, 0, 0, "#cfd4d8", c["w"], 1))))); m.box("body", sx * (W / 2 - 4), 12, b + .4, 7, 4.4, 1.6, TAIL.but(decal=on("south", lambda c, o: (px(o, 0, 3, "#ffe2c8", c["w"], 1, True), px(o, 0, 0, "#a8161a", c["w"], 1))))); m.box("body", sx * (W / 2 + 1.6), 18.6, z0 + 6, 3.4, 3, 2, P.but(glow=False))
    m.box("body", 0, 12, b + .5, 9, 3.4, 1.2, Mat("#f0ead6", on("south", lambda c, o: [px(o, i, 1, "#2a3a6a") for i in (1, 2, 4, 5, 7)]), noise=0)); [m.box("body", sx * 9, 4.4, b - 1, 2, 1.6, 4, CHR) for sx in (-1, 1)]
    # glasshouse
    rw = W - 5; ra, rb = z0 + rake[0], z1 - rake[1]; m.box("body", 0, roof - 1.6, (ra + rb) / 2, rw, 1.8, rb - ra + 1, P); m.box("body", 0, roof, (ra + rb) / 2, rw - 4, .6, rb - ra - 4, P)
    v.raked("glass", rw - 3, y - .4, z0, roof - .8, ra, .6, GL); v.raked("glass", rw - 3, y - .4, z1, roof - .8, rb, .6, GL)
    for sx in (-1, 1):
        x = sx * (rw / 2 - .9); v.raked("body", 1.9, y - .4, z0, roof - .8, ra, 2, P, x); v.raked("body", 1.9, y - .4, z1, roof - .8, rb, 2.4, P, x); m.box("body", x, y - .4, (ra + rb) / 2 + 1, 1.6, roof - y, 2, P)
        n = 4
        for i in range(n): u = i / n; h = (roof - 1.2 - y) / n; a, c = z0 + rake[0] * (u + .5 / n), z1 - rake[1] * (u + .5 / n); m.box("glass", x, y - .4 + i * h, (a + c) / 2, .5, h, c - a, GL if i else GL.but())
    # cabin
    SE = Mat("#4a4038" if name != "taxi" else "#2f2f38", noise=.4); m.box("body", 0, 17, z0 + 7, rw - 4, 5, 4, DK); [m.box("body", sx * 6.6, 13, z0 + 21, 9, 13, 3, SE, rot=(-8, 0, 0)) for sx in (-1, 1)]; [m.box("body", sx * 6.6, 25.6, z0 + 22.6, 5, 3, 2, SE, rot=(-8, 0, 0)) for sx in (-1, 1)]; m.box("body", 0, 13, z1 - 8, rw - 5, 12, 3, SE, rot=(-12, 0, 0)); m.box("body", 6.6, 20, z0 + 10.4, 7, 7, 1, Mat("#17171b", on(("north", "south"), lambda c, o: o.__setitem__((slice(1, 6), slice(1, 6)), 0))), rot=(-24, 0, 0))
    v.wheels(zs)
    if extra: extra(v, m)
    return m
def lightbar(m, y, z, w, d=4):
    m.box("body", 0, y, z, w, 1.2, d, DK); m.bone("lightR", (0, y, z), "body").bone("lightB", (0, y, z), "body"); m.box("lightR", -w / 4, y + 1, z, w / 2 - 2, 2.6, d - .6, Mat("#ff2a22", glow=True, noise=0)); m.box("lightB", w / 4, y + 1, z, w / 2 - 2, 2.6, d - .6, Mat("#2f7bff", glow=True, noise=0)); m.box("body", 0, y + 1, z, 3, 2.2, d - 1, CHR)
SEDANS = dict(black="#2a2c33", white="#e6e5df", silver="#9aa1a8", red="#a32a26", blue="#274d8a", green="#2f5a48")
def all_models():
    out = {}
    def cab(o, w, h, front, X):
        a = X(-1) if front else X(19); text(o, "TAXI", X(-8) if front else X(8), 3, "#1a1a1e"); [px(o, x, h - 2, "#1a1a1e" if (x // 2) % 2 else "#f4f0e2", 1, 1) for x in range(w)]; [px(o, x, h - 1, "#f4f0e2" if (x // 2) % 2 else "#1a1a1e", 1, 1) for x in range(w)]
    def sign(v, m): m.box("body", 0, 31.6, 5, 17, 1, 6, DK); T = Mat("#fff1b0", on(("north", "south"), lambda c, o: (px(o, 0, 0, "#1a1a1e", c["w"], 1), text(o, "TAXI", 1, 1, "#1a1a1e"))), glow=True, noise=0); m.box("body", 0, 32.4, 5, 17, 7, 4, T)
    out["taxi"] = car("taxi", "#f5b81c", decal=cab, extra=sign); out["sedan"] = car("sedan", SEDANS["black"])
    def pol(o, w, h, front, X): px(o, 0, 4, "#2a56b0", w, 4); px(o, 0, 3, "#f2c23a", w, 1); s = X(-11) if front else X(12); text(o, "POLICE", s, 4 - 1, "#ffffff")
    out["police"] = car("police", "#eceff2", decal=pol, extra=lambda v, m: (lightbar(m, 31.4, 6, 24), m.box("body", 0, 7, -42.6, 20, 9, 1.4, Mat("#33333b", on(("north", "south"), lambda c, o: o.__setitem__((slice(2, 7), slice(3, 17)), 0)), plate=True))))
    out["suv"] = car("suv", "#3b4650", L=78, W=33, roof=36, cab=(-14, 37), rake=(9, 3), extra=lambda v, m: [m.box("body", sx * 11, 36.4, 10, 1.4, 1.4, 34, CHR) for sx in (-1, 1)])
    # --- box van and ambulance share a cab-and-body chassis
    def truck(name, paint, box, L, boxart, H=50, W=36, zs=None):
        v = Van(name, L, W, (8, 4, 1.4), 15); m = v.m; v.paint = paint; P = Mat(paint, noise=.18, plate=True); B = Mat(box, noise=.18, plate=True); f = -L / 2; b = L / 2; zs = zs or (f + 14, b - 22); c1 = f + 36
        m.box("body", 0, 6, 0, W - 6, 5, L - 4, DK); m.box("body", 0, 9, f + 18, W - 2, 13, 36, P.but(decal=chain(v.side(lambda o, w, h, fr: (px(o, w // 2 + (3 if fr else -4), 0, tones(paint)[0], 1, h), px(o, w // 2 + (6 if fr else -9), 2, tones(paint)[4], 3, 1))), lambda c, o: van_arch(v, c, o, 14 - 18, 9)))); m.box("body", 0, 21.6, f + 8, W - 4, 3, 15, P, rot=(6, 0, 0)); m.box("body", 0, 8, f - .8, W - 1, 5, 3, DK); m.box("body", 0, 14, f - .4, W - 15, 6, 1.4, CHR.but(decal=on("north", lambda c, o: [px(o, 1, j, "#1c1c22", c["w"] - 2, 1) for j in (1, 3)])))
        for sx in (-1, 1): m.box("body", sx * (W / 2 - 4.6), 14.4, f - .3, 6, 5, 1.6, LAMP); m.box("body", sx * (W / 2 + 1.6), 25, f + 16, 3, 7, 2, DK)
        v.raked("glass", W - 7, 22, f + 14, 37, f + 21, .6, GL); m.box("body", 0, 36.6, f + 28, W - 4, 2.4, 17, P)
        for sx in (-1, 1): x = sx * (W / 2 - 2.8); v.raked("body", 2, 22, f + 14, 37, f + 21, 2, P, x); m.box("glass", x, 22, f + 27, .5, 14.6, 13, GL); m.box("body", x, 22, f + 35, 1.6, 15, 3, P); m.box("glass", x, 22, f + 19, .5, 6, 4, GL)
        m.box("body", 0, 20, f + 20, W - 8, 5, 5, DK); [m.box("body", sx * 7.6, 16, f + 34, 10, 16, 3, Mat("#4a4038")) for sx in (-1, 1)]; m.box("body", 7.6, 24, f + 24, 8, 8, 1, Mat("#17171b", on(("north", "south"), lambda c, o: o.__setitem__((slice(1, 7), slice(1, 7)), 0))), rot=(-34, 0, 0))
        BL = b - c1; m.box("body", 0, 10, c1 + BL / 2, W, H - 10, BL, B.but(decal=chain(v.side(lambda o, w, h, fr: boxart(o, w, h)), lambda c, o: van_arch(v, c, o, zs[1] - (c1 + BL / 2), 10), on("south", lambda c, o: (px(o, c["w"] // 2, 2, tones(box)[0], 1, c["h"] - 5), px(o, 2, 2, tones(box)[0], c["w"] - 4, 1), px(o, 2, 2, tones(box)[0], 1, c["h"] - 5), px(o, c["w"] - 3, 2, tones(box)[0], 1, c["h"] - 5), px(o, c["w"] // 2 - 3, c["h"] // 2, "#6a6f76", 2, 4), px(o, c["w"] // 2 + 2, c["h"] // 2, "#6a6f76", 2, 4)))))); m.box("body", 0, H - .4, c1 + BL / 2, W - 2, 1, BL - 2, B)
        for sx in (-1, 1): m.box("body", sx * (W / 2 - 3), 12, b + .3, 4, 7, 1.2, TAIL); [m.box("body", sx * (W / 2 - 3), H - 3, z, 4, 2, 1, AMBR) for z in (b + .3, c1 - .3)]
        m.box("body", 0, 7, b + 1, W - 2, 3, 3, DK); v.wheels(zs, 5, dual=(1,)); return m, v
    def van_arch(v, c, o, z, y0):
        if c["face"] not in ("east", "west"): return
        L, h = c["w"], c["h"]
        for X in range(L):
            q = X + .5 - L / 2; q = q if c["face"] == "west" else -q
            for Y in range(h):
                d = math.hypot(q - z, (y0 + h - Y - .5) - v.r / 2)
                if d < v.r / 2 + 1.8: px(o, X, Y, "#17171b")
    def freight(o, w, h): px(o, 3, 8, "#2f6f5c", w - 6, 13); px(o, 3, 7, "#d9a53a", w - 6, 1); px(o, 3, 21, "#d9a53a", w - 6, 1); text(o, "ORCHARD", (w - width("ORCHARD", 2)) // 2, 9, "#fff3d6", 2); text(o, "FREIGHT CO", (w - width("FREIGHT CO")) // 2, 24, "#6a6a62")
    out["van"] = truck("van", "#d8d4c6", "#e4e0d2", 104, freight)[0]
    def med(o, w, h): px(o, 0, 14, "#e8641f", w, 7); px(o, 0, 22, "#2a56b0", w, 1); text(o, "AMBULANCE", (w - width("AMBULANCE")) // 2, 15, "#ffffff"); px(o, w // 2 - 1, 3, "#d8282a", 3, 9); px(o, w // 2 - 4, 6, "#d8282a", 9, 3)
    am, _ = truck("ambulance", "#f0f1ee", "#f0f1ee", 96, med, H=46); lightbar(am, 39, -24, 26); out["ambulance"] = am
    # --- fire engine
    v = Van("engine", 150, 40, (11, 4.4, 1.6), 17); m = v.m; v.paint = "#c3261f"; P = Mat("#c3261f", noise=.18, plate=True); CR = Mat("#f0e6cf", noise=.2); zs = (-48, 40)
    band = v.side(lambda o, w, h, fr: (px(o, 0, h // 2, "#f4f0e2", w, 4), px(o, 0, h // 2 - 1, "#e3b23a", w, 1), px(o, 0, h // 2 + 4, "#e3b23a", w, 1)))
    m.box("body", 0, 7, 0, 34, 5, 144, DK); m.box("body", 0, 10, -48, 40, 17, 54, P.but(decal=chain(band, lambda c, o: van_arch(v, c, o, 0, 10)))); m.box("body", 0, 43, -48, 40, 4, 54, P); [m.box("body", x, 27, z, 3, 16, 3, P) for x in (-18.4, 18.4) for z in (-73.4, -48, -22.6)]; m.box("body", 0, 27, -21.6, 40, 16, 1.4, P); m.box("glass", 0, 27, -74, 34, 16, .6, GL); [m.box("glass", s * 19.2, 27, z, .5, 16, 22, GL) for s in (-1, 1) for z in (-60.6, -35.4)]
    m.box("body", 0, 9, -76, 41, 6, 4, CHR); m.box("body", 0, 16, -75.4, 18, 9, 1.4, CHR.but(decal=on("north", lambda c, o: [px(o, 1, j, "#1c1c22", c["w"] - 2, 1) for j in (1, 3, 5, 7)]))); [m.box("body", s * 15, 17, -75.3, 7, 6, 1.4, LAMP) for s in (-1, 1)]; [m.box("body", s * 9, 14, z, 10, 18, 3, Mat("#33333b")) for s in (-1, 1) for z in (-54, -28)]; m.box("body", 0, 24, -68, 36, 5, 7, DK); m.box("body", 9, 29, -62.6, 9, 9, 1, Mat("#17171b", on(("north", "south"), lambda c, o: o.__setitem__((slice(1, 8), slice(1, 8)), 0))), rot=(-34, 0, 0))
    m.box("body", 0, 10, -12, 38, 28, 18, CHR.but(decal=on(("east", "west"), lambda c, o: ([px(o, 2 + i * 4, 3, "#f4f0e2", 3, 3) for i in range(4)], [px(o, 3 + i * 4, 4, "#c3261f") for i in range(4)], [px(o, 2 + i * 6, 10, "#7a5a1c", 4, 4) for i in range(3)], [px(o, 3 + i * 6, 11, "#e3b23a", 2, 2) for i in range(3)], px(o, 1, 18, "#1c1c22", 16, 7), [px(o, 1, 19 + 2 * j, "#8a8f96", 16, 1) for j in range(3)]))))
    m.box("body", 0, 10, 35.6, 40, 30, 77, P.but(decal=chain(v.side(lambda o, w, h, fr: ([(px(o, 3 + i * 18, 2, "#c9cfd6", 16, 11), px(o, 3 + i * 18, 2, "#eef2f5", 16, 1), [px(o, 3 + i * 18, 4 + 2 * j, "#8e959d", 16, 1) for j in range(5)]) for i in range(4)], px(o, 0, h // 2, "#f4f0e2", w, 6), px(o, 0, h // 2 - 1, "#e3b23a", w, 1), px(o, 0, h // 2 + 6, "#e3b23a", w, 1), text(o, "ENGINE 9", (w - width("ENGINE 9")) // 2, h // 2 + 1, "#a81e1a"))), lambda c, o: van_arch(v, c, o, 4.4, 10), on("south", lambda c, o: [px(o, i, j, "#e3b23a" if ((i + j) // 4) % 2 else "#a81e1a") for i in range(c["w"]) for j in range(8, 22)]))))
    m.box("body", 0, 40, 35.6, 32, 3, 72, Mat("#8e959d")); m.box("body", 0, 43, 35, 20, 2, 70, Mat("#e6e0cc", noise=.3)); [m.box("body", s * 6.6, 45, 20, 2, 3, 104, CHR) for s in (-1, 1)]; [m.box("body", 0, 45.8, -28 + i * 8, 12, 1.4, 1.4, CHR) for i in range(13)]
    for s in (-1, 1): m.box("body", s * 17, 14, 74.4, 5, 9, 1.2, TAIL); m.box("body", s * 17, 36, 74.4, 5, 3, 1.2, AMBR); m.box("body", s * 21.6, 28, -72, 3, 9, 2, CHR)
    m.box("body", 0, 7, 77, 40, 3, 6, CHR); lightbar(m, 47, -60, 34, 6); v.wheels(zs, 6, dual=(1,)); out["engine"] = m
    # --- city bus
    v = Van("bus", 176, 42, (12, 4.4, 1.6), 16); m = v.m; v.paint = "#e8ebec"; P = Mat("#e8ebec", noise=.14, plate=True); BL = "#2563ae"; zs = (-58, 48); f, b = -88, 88
    lower = v.side(lambda o, w, h, fr: (px(o, 0, h - 9, BL, w, 4), px(o, 0, h - 4, "#e3b23a", w, 1), fr and [(px(o, x, 0, "#33333b", 18, h - 2), px(o, x + 1, 0, "#8fbccb", 7, h - 4), px(o, x + 10, 0, "#8fbccb", 7, h - 4)) for x in (3, 84)]))
    m.box("body", 0, 6, 0, 40, 4, 172, DK); m.box("body", 0, 9, 0, 42, 13, 176, P.but(decal=chain(lower, lambda c, o: [van_arch(v, c, o, z, 9) for z in zs]))); m.box("body", 0, 43, 0, 42, 6, 176, P.but(decal=v.side(lambda o, w, h, fr: (px(o, 0, h - 1, BL, w, 1), px(o, (22 if fr else w - 62), 0, "#17171b", 40, 6), text(o, "M9 ORCHARD", (23 if fr else w - 61), 0, "#ffb43a", 1, True))))); m.box("body", 0, 49, 10, 36, 3, 60, Mat("#cfd4d6", plate=True)); m.box("body", 0, 49, 62, 34, 4, 30, Mat("#b6bcc0", plate=True, fold=.4))
    m.box("glass", 0, 22, f + .3, 37, 21, .6, GL); m.box("glass", 0, 25, b - .3, 37, 16, .6, GL); [m.box("glass", s * 20.6, 22, 0, .5, 21, 172, GL) for s in (-1, 1)]; [m.box("body", s * 20, 22, z, 1.8, 21, 2.4, Mat("#33333b")) for s in (-1, 1) for z in (-86, -66, -44, -22, 0, 22, 44, 66, 86)]
    m.box("body", 0, 43.4, f - .5, 38, 5.6, 1, Mat("#17171b", on("north", lambda c, o: text(o, "M9 ORCHARD", 0, 0, "#ffb43a", 1, True)), noise=0)); m.box("body", 0, 8, f - 1, 43, 5, 3, DK); [m.box("body", s * 15, 14, f - .4, 8, 5, 1.4, LAMP) for s in (-1, 1)]; [m.box("body", s * 24, 30, f - 1, 3, 9, 2, DK) for s in (-1, 1)]; [m.box("body", s * 17, y, b + .3, 6, 5, 1.2, TAIL) for s in (-1, 1) for y in (13, 38)]; m.box("body", 0, 10, b + .3, 26, 11, 1.2, Mat("#3a3a42", on("south", lambda c, o: [px(o, 1, j, "#1c1c22", c["w"] - 2, 1) for j in range(1, 11, 2)])))
    SE = Mat("#2c6fb0", noise=.3); [(m.box("body", s * 13, 20, -40 + i * 14, 12, 5, 9, SE), m.box("body", s * 13, 25, -36 + i * 14, 12, 11, 2, SE)) for s in (-1, 1) for i in range(9) if not (s < 0 and i in (1, 2))]; m.box("body", 11, 19, -72, 11, 6, 9, DK); m.box("body", 11, 25, -68, 11, 13, 2, DK); m.box("body", 11, 25, -80, 10, 10, 1, Mat("#17171b", on(("north", "south"), lambda c, o: o.__setitem__((slice(1, 9), slice(1, 9)), 0))), rot=(-50, 0, 0)); [m.box("body", s * 8, 22, z, 1, 21, 1, Mat("#e3b23a", noise=.1)) for s in (-1, 1) for z in (-44, 0, 44)]
    v.wheels(zs, 6, dual=(1,)); out["bus"] = m; return out
# half-lengths and heights in blocks, seats, top speed and health: used by entities.py and by the traffic script
SPEC = {n: dict(half=h, h=hh, seats=s, speed=sp, hp=hp) for n, h, hh, s, sp, hp in (
    ("taxi", 2.5, 1.95, [[.42, .32, -.15], [-.42, .32, -.15], [.42, .32, 1.1], [-.42, .32, 1.1]], .62, 60), ("sedan", 2.5, 1.95, [[.42, .32, -.15], [-.42, .32, -.15], [.42, .32, 1.1], [-.42, .32, 1.1]], .66, 60), ("police", 2.5, 1.95, [[.42, .32, -.15], [-.42, .32, -.15], [.42, .32, 1.1], [-.42, .32, 1.1]], .78, 80), ("suv", 2.45, 2.2, [[.42, .45, -.2], [-.42, .45, -.2], [.42, .45, 1.3], [-.42, .45, 1.3]], .6, 80),
    ("van", 3.25, 3.1, [[.48, .7, -1.35], [-.48, .7, -1.35]], .5, 100), ("ambulance", 3, 2.9, [[.48, .7, -1.05], [-.48, .7, -1.05]], .66, 100), ("engine", 4.7, 3, [[.56, .8, -3.4], [-.56, .8, -3.4], [.56, .8, -1.85], [-.56, .8, -1.85]], .56, 160), ("bus", 5.5, 3, [[.69, 1, -4.55], [.8, 1.1, -2.4], [-.8, 1.1, -2.4], [.8, 1.1, -.7], [.8, 1.1, .2], [-.8, 1.1, .2], [.8, 1.1, 1.9], [-.8, 1.1, 1.9]], .46, 160))}
def driver(n, m):
    x, _, z = SPEC[n]["seats"][0]; x, z = x * 16, z * 16; y = SPEC[n]["seats"][0][1] * 16 + 9; coat, skin, hat = {"taxi": ("#7a5a34", "#c58a5e", "#4a4a52"), "police": ("#24386a", "#8a5a3c", "#1a2a52"), "ambulance": ("#e9e6da", "#d8a078", "#c5302a"), "engine": ("#c9a13a", "#b87a50", "#a82a22"), "bus": ("#2c4a7a", "#7a4c34", "#2c4a7a"), "van": ("#8a5a34", "#d8a078", "#5a7a3a")}.get(n, ("#5a4a6a", "#c58a5e", "#3a2a22"))
    m.bone("driver", (x, y, z), "body"); m.box("driver", x, y, z, 7, 9, 4, Mat(coat)); m.box("driver", x, y + 9, z - .4, 6, 6, 6, Mat(skin, on("north", lambda c, o: (px(o, 1, 2, "#ffffff"), px(o, 4, 2, "#ffffff"), px(o, 2, 2, "#20202a"), px(o, 3, 2, "#20202a"), px(o, 1, 4, "#7a3a2a", 4, 1))))); m.box("driver", x, y + 13, z - .4, 6.6, 2.6, 6.8, Mat(hat)); [m.box("driver", x + s * 4.4, y + 4, z - 3.4, 2.4, 2.6, 8, Mat(coat), rot=(14, 0, 0)) for s in (-1, 1)]
def emit():
    M = all_models(); [driver(n, m) for n, m in M.items()]
    for n, m in M.items():
        m.emit()
        if n == "sedan":
            for k, c in SEDANS.items(): q = car("sedan", c); driver("sedan", q); _, t = q.build(); save_png(RP / f"textures/{NS}/entity/vehicle_sedan_{k}.png", t)
    return M

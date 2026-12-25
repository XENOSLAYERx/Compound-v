"""What the three saps do to a person. Each is an overlay on the shared citizen skeleton, drawn on top of the person's own
clothes, so all eight professions can be changed and are still recognisable afterwards."""
from .mobs import *
from .mobs import art, vein, Crystal, Flame, shard, tongue
from .cast import Mat, chain, on, skeleton, SIDES, BOTH, tones
class Clear(Mat):
    """Paints only its decal; the person underneath shows through."""
    def __init__(s, decal): super().__init__("#000000", decal)
    def paint(s, c): o = np.zeros((c["h"], c["w"], 4)); s.decal(c, o); return o
BARK, BARKD = "#6b4a2e", "#4a3220"
def grain(col=BARK):
    def d(c, o):
        r = rng((c["key"], "gr")); t = tones(col)
        for x in range(0, c["w"], 2):
            k = int(r.integers(0, 3)); px(o, x, k, t[0], 1, max(1, c["h"] - k - int(r.integers(0, 3)))); r.random() < .4 and px(o, x + 1, int(r.integers(c["h"])), t[4], 1, 2)
    return d
def eyes(a, b): return Clear(on("north", lambda c, o: (px(o, 1, 4, a, 2, 1, True), px(o, 5, 4, b, 2, 1, True), px(o, 1, 3, a, 2, 1, True), px(o, 5, 3, b, 2, 1, True))))
def perennial():
    m = skeleton(Model("graft.perennial", 1, (4, 3.4, 1.4))); B = lambda *d: Mat(BARK, chain(grain(), *d), noise=.4); V = vein(AMB, AMBL)
    m.box("head", 0, 24, 0, 8, 8, 8, eyes(AMB, AMBL), inflate=.62); m.box("head", -3, 27, .4, 4, 6, 9, B(), inflate=.2); m.box("head", -2.4, 32, 1, 3, 2, 6, B()); shard(m, "head", -2.6, 33, 2.4, 2, 7, B(), (-24, 0, 24)); shard(m, "head", -4, 31, 3.4, 2, 5, B(), (-40, 0, 50))
    m.box("body", 0, 13, 0, 8, 11, 4, Clear(on("north", lambda c, o: (px(o, 1, 1, BARKD, 6, 8), px(o, 2, 2, AMB, 4, 6, True), px(o, 3, 3, HOT, 2, 3, True), px(o, 3, 6, AMBL, 2, 1, True), px(o, 0, 3, AMB, 1, 1, True), px(o, 7, 5, AMB, 1, 2, True)))), inflate=.55); m.box("body", 3.4, 21, 0, 6, 4, 7, B()); m.box("body", 0, 15, 2.8, 8, 9, 2, B(V)); shard(m, "body", -2, 22, 3.6, 3, 9, B(), (52, 0, 14)); shard(m, "body", 2.4, 20, 3.6, 2, 7, B(), (60, 0, -20))
    m.box("rightArm", -7.8, 17, 0, 8, 9, 8, B(V)); m.box("rightArm", -8.6, 24, 0, 7, 3, 7, Mat("#5f8a3a", noise=1.1)); m.box("rightForearm", -8.4, 9, 0, 9, 9, 9, B(vein(AMB, AMBL, 2))); m.box("rightForearm", -8.4, 4, -.4, 10, 6, 10, B()); [m.box("rightForearm", -8.4 + x, 1.6, -4 + z, 3, 4, 3, Mat(BARKD, noise=.5)) for x, z in ((-3.4, 0), (0, -1), (3.4, 0))]; m.box("rightForearm", -8.4, 5.6, -5.6, 6, 2.6, 1, Mat(AMB, glow=True, noise=0))
    m.box("leftForearm", 6, 13, 0, 4, 5, 4, B(), inflate=.5)
    for s, n in BOTH: m.box(n + "Shin", s * 2, 0, -.2, 4, 5, 5, B(), inflate=.45); m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, Clear(V), inflate=.4)
    return m
def wildtype():
    m = skeleton(Model("graft.wildtype", 1, (4, 3.4, 1.4))); P, T = Crystal("#c22a86", "#ffb0e0", MAG), Crystal("#1a9c94", "#b8fff4", TEAL); V, W = vein(MAG, "#ffd0ee"), vein(TEAL, "#e0fffa")
    m.box("head", 0, 24, 0, 8, 8, 8, eyes(MAG, TEAL), inflate=.62); shard(m, "head", 3, 30.4, 0, 4, 9, P, (-14, 0, -26)); shard(m, "head", 0, 31.4, 2, 3, 7, T, (18, 0, -4)); shard(m, "head", 4, 27, 1.6, 3, 7, T, (16, 0, -66))
    m.box("body", 0, 12, 0, 8, 12, 4, Clear(lambda c, o: (W if c["face"] in ("east", "north") else V)(c, o)), inflate=.6); shard(m, "body", 2.6, 21, 2, 5, 14, P, (42, 0, -18)); shard(m, "body", -2.4, 19, 2, 5, 12, T, (54, 0, 20)); shard(m, "body", 0, 15, 2, 4, 9, P, (70, 0, 0)); shard(m, "body", 5, 22, 0, 4, 9, T, (0, 0, -38))
    m.box("leftArm", 6.6, 17, 0, 6, 8, 6, P); m.box("leftForearm", 7, 11, 0, 7, 7, 7, T); shard(m, "leftForearm", 7, 12, -1, 6, 20, P, (164, 0, 0)); shard(m, "leftForearm", 9.4, 13, 0, 4, 11, T, (180, 0, -34)); shard(m, "leftForearm", 5.6, 13, 2, 3, 9, P, (200, 0, 18))
    m.box("rightArm", -6, 18, 0, 4, 6, 4, Clear(V), inflate=.45); m.box("rightForearm", -6, 12, 0, 4, 6, 4, Clear(V), inflate=.45); shard(m, "rightForearm", -8, 14, 0, 3, 7, P, (0, 0, 60))
    for s, n in BOTH: m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, Clear(W if s > 0 else V), inflate=.42); m.box(n + "Shin", s * 2, 1, 0, 4, 5, 4, Clear(W if s > 0 else V), inflate=.42)
    shard(m, "leftLeg", 4, 8, 0, 3, 7, P, (0, 0, -72)); return m
def daylily():
    m = skeleton(Model("graft.daylily", 1, (4, 3.6, 1.4))); V = vein(FO, FW, 2, .8); CH = lambda *d: Mat("#3a2a2c", chain(*d), noise=.7)
    m.box("head", 0, 24, 0, 8, 8, 8, Clear(on("north", lambda c, o: (px(o, 1, 3, FW, 2, 2, True), px(o, 5, 3, FW, 2, 2, True), px(o, 2, 6, FY, 4, 1, True), px(o, 1, 5, FO, 1, 1, True), px(o, 6, 5, FO, 1, 2, True), px(o, 0, 2, FC, 1, 3, True)))), inflate=.62)
    m.bone("flame", (0, 31, 0), "head"); [tongue(m, "flame", x, y, z, w, h, r) for x, y, z, w, h, r in ((0, 31, 0, 7, 13, (-12, 0, 0)), (-3, 30, 1, 5, 10, (-24, 0, 22)), (3, 30, 1, 5, 10, (-24, 0, -22)), (0, 30, 3.4, 6, 12, (-46, 0, 0)), (0, 26, 4, 5, 9, (-70, 0, 0)))]
    m.box("body", 0, 12, 0, 8, 12, 4, Clear(V), inflate=.6); m.box("body", 0, 20, 0, 9, 4, 5, Clear(lambda c, o: [px(o, x, 0, "#2c2022", 1, 1 + (x * 7 + len(c["face"])) % 4) for x in range(c["w"])]), inflate=.35)
    for s, n in BOTH:
        m.box(n + "Forearm", s * 6, 11.4, 0, 4, 6.6, 4, CH(V), inflate=.4); m.bone(n + "Flame", (s * 6, 14, 0), n + "Forearm"); [tongue(m, n + "Flame", s * 6 + x, y, z, w, h, (rx, 0, 0)) for x, y, z, w, h, rx in ((0, 13, 1, 6, 11, -34), (0, 11.4, 0, 5, 8, 180), (0, 16, 1.6, 4, 9, -58))]
        m.box(n + "Leg", s * 2, 6, 0, 4, 6, 4, Clear(vein(FO, FY)), inflate=.42); m.box(n + "Shin", s * 2, 0, -.2, 4, 5, 5, CH(V), inflate=.3)
    return m
def ALL(): return [perennial(), wildtype(), daylily()]

"""People after a sap. Same face and hair (`bare.<job>`), and a proper costume over it: a caped strongman, a hooded villain
and a fire user. The rules are in mobs.py."""
from .mobs import *
from .mobs import CYAN, FIRE, PINK, Clear, Energy, Flat, art, band, body, brute, cloak, fire_arms, fire_hair, hood, limbs, soft
from . import cast
from .cast import chain, hem, on, skeleton, BOTH
def look(m, a, b, extra=None):
    """Lit irises exactly over the person's own eyes."""
    m.box("head", 0, 24, 0, 8, 8, 8, Clear(chain(on("north", lambda c, o: (px(o, 2, 4, a, 1, 1, True), px(o, 5, 4, b, 1, 1, True))), extra)), inflate=.06)
def bare(job):
    """Only the head: every suit covers the rest of the body."""
    m = skeleton(Model(f"bare.{job}", 1, (3, 3, 1.2))); sk, hair, fc, style = cast.LOOK[f"citizen.{job}"]; cast.person_head(m, sk, hair, fc, style); return m
def ironwood():
    m = skeleton(Model("graft.perennial", 1, (4.2, 3.6, 1.4)), sh=8); V, G = Flat(VERD), Flat(BRASS); b = soft(BRASS); P = {"B": b[2], "b": b[3], "g": b[1], "a": (AMB, True), "A": (HOT, True), "d": soft(VERD)[0]}
    look(m, AMB, AMB); brute(m, V.but(decal=chain(art("north", ("BBbBBBBBbBBB", ".BBBbBBbBBB.", "..BBBaaBBB..", "...BaAAaB...", "....BaaB....", ".....BB.....", "............", "ddddd..ddddd"), P), art("south", ("BBbBBBBBbBBB",), P))), Flat(DEEP), V, G, V.but(decal=band(3, 1, BRASS)), G, G.but(decal=art("north", ("aaaa", "aaaa"), P, 3))); cloak(m, Flat(CREAM), BRASS, 12, 20, 3.8); [m.box("body", s * 4.6, 22.4, -3.2, 2, 2, 1, Flat(AMB)) for s in (-1, 1)]; return m
def shatter():
    m = skeleton(Model("graft.wildtype", 1, (4, 3.6, 1.4))); I, U = Flat(INK), Flat(VIO); v = {"V": VIO, "v": VIOL, "M": (MAG, True), "T": (TEAL, True), "K": "#191521"}
    look(m, MAG, TEAL, on("north", lambda c, o: (px(o, 0, 5, soft(INK)[2], 8, 3), px(o, 1, 6, soft(INK)[0], 6, 1), px(o, 1, 4, "#191521"), px(o, 6, 4, "#191521")))); hood(m, U, VIOL)
    body(m, I.but(decal=art("north", ("VV....VV", "VVV..VVV", "...MM...", "..MM....", ".MMMM...", "...MMT..", "....TT..", "...TTTT.", ".....TT.", "....TT.."), v)), VIO, STEEL_); m.box("body", 0, 21, 0, 8, 3, 4, U.but(decal=chain(hem(1), on("north", lambda c, o: o.__setitem__((slice(None), slice(3, 5)), 0)))), inflate=.6); cloak(m, U, VIOL, 11, 20, 2.8)
    limbs(m, I, None, I, U); [(m.box(n + "Arm", s * 6, 21.4, 0, 4, 2.6, 4, U, inflate=.5), m.box(n + "Forearm", s * 6, 16.6, 0, 4, 1.4, 4, Flat(STEEL_), inflate=.3), m.box(n + "Forearm", s * 6, 11.8, 0, 4, 5, 4, Energy(E), inflate=.35), m.bone(n + "Flame", (s * 6, 12, 0), n + "Forearm"), [m.box(n + "Flame", s * 6 + dx * s, y, z, w, w, w, Energy(E), rot=(20, 35, 0)) for dx, y, z, w in ((3.4, 13, -2.4, 1.2), (3.2, 9.8, 1.6, 1.4), (-.6, 9.2, -2.8, 1))]) for s, n, E in ((-1, "right", PINK), (1, "left", CYAN))]; return m
def candle():
    m = skeleton(Model("graft.daylily", 1, (3.6, 3.6, 1.4))); K = Flat(COAL); P = {"C": CORAL, "y": BRASS, "o": (FO, True), "w": (FW, True)}
    look(m, FY, FY); body(m, K.but(decal=chain(art("north", ("CC....CC", ".CC..CC.", "..CCCC..", "...CC...", "...oo...", "..owwo..", "..owwo..", "...oo..."), P), art("south", ("CC....CC", ".CC..CC.", "..CCCC..", "...CC..."), P))), CORAL, BRASS); limbs(m, None, None, K.but(decal=on(("east", "west"), lambda c, o: px(o, 1, 0, CORAL, 2, 6))), Energy(FIRE, 2)); fire_arms(m, COAL); fire_hair(m); return m
def ALL(): return [ironwood(), shatter(), candle(), *(bare(k.split(".")[1]) for k in cast.LOOK if k.startswith("citizen."))]

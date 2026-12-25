"""Item icons, HUD glyph page, power-menu art, item definitions."""
import math
from .core import *
from .model import px
N = 32
yy, xx = np.mgrid[0:N, 0:N] + .5
class Icon:
    def __init__(s): s.o = np.zeros((N, N, 4))
    def fill(s, m, base, light=.5, key="i"):
        r = ramp(base, 7); v = .5 + (16 - xx + 16 - yy) / 64 * light * 2 + (value_noise(N, N, 3, (key, base)) - .5) * .14; q = np.clip(np.round(v * 6), 0, 6).astype(int); s.o[m, :3] = r[q][m]; s.o[m, 3] = 255; return s
    def flat(s, m, c): s.o[m, :3] = hexc(c); s.o[m, 3] = 255; return s
    def line(s, col="#1b1520"):
        a = s.o[..., 3] > 0; b = np.zeros_like(a)
        p = np.pad(a, 1)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): b |= np.roll(p, (dy, dx), (0, 1))[1:-1, 1:-1]
        m = b & ~a; s.o[m, :3] = hexc(col); s.o[m, 3] = 255; return s
def rot(deg, cx=16, cy=16): a = np.radians(deg); return (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a), -(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)
def box(u, v, x0, y0, x1, y1): return (u >= x0) & (u < x1) & (v >= y0) & (v < y1)
R = lambda cx, cy: np.hypot(xx - cx, yy - cy)
def poly(*pts):
    m = np.zeros((N, N), bool); q = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    for (x1, y1), (x2, y2) in q: c = (y1 > yy) != (y2 > yy); m ^= c & (xx < (x2 - x1) * (yy - y1) / (y2 - y1 + 1e-9) + x1)
    return m
def seg(x1, y1, x2, y2, w): t = np.clip(((xx - x1) * (x2 - x1) + (yy - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2), 0, 1); return np.hypot(xx - x1 - t * (x2 - x1), yy - y1 - t * (y2 - y1)) < w
def path(pts, w): return np.any([seg(*p, *q, w) for p, q in zip(pts, pts[1:])], 0)
def powers():
    """Twenty power icons. Each has its own outline so they read at thumb size without colour."""
    O = {}; TH = np.arctan2(yy - 16, xx - 16); RR = R(16, 16)
    i = Icon(); eye = (np.abs(yy - 9) < 6 * np.sqrt(np.maximum(0, 1 - ((xx - 10) / 9) ** 2))); i.fill(eye, "#f4ead8"); i.flat(R(10, 9) < 4.4, "#c4160c").flat(R(10, 9) < 2.2, "#ffe08a"); i.fill(poly((10, 7.5), (31, 22), (31, 31), (22, 31), (8.5, 10)) & ~(R(10, 9) < 4), "#e8300c"); i.flat(poly((12, 11), (30, 26), (27, 30), (11.5, 12.5)), "#ffb04a"); i.flat(seg(13, 13, 28, 28, .9), "#fff6d0"); O["heat"] = i.line()
    i = Icon(); boot = poly((13, 5), (22, 5), (22, 17), (29, 21), (29, 26), (12, 26)); i.fill(boot, "#d8341c"); i.fill(poly((11, 26), (30, 26), (30, 29), (11, 29)), "#f4ead8"); i.flat(poly((13, 8), (22, 8), (22, 11), (13, 11)), "#ffd84a"); [i.fill(poly((x0, y0), (12, y0), (12, y0 + 2.6), (x0 + 3, y0 + 2.6)), "#ffc02a") for x0, y0 in ((3, 8), (0, 14), (4, 20))]; O["speed"] = i.line()
    i = Icon(); i.fill(poly((7, 9), (25, 9), (27, 13), (27, 21), (23, 25), (23, 31), (10, 31), (10, 25), (5, 20), (5, 12)), "#d89a6a"); [i.flat(poly((x, 9), (x + 1.2, 9), (x + 1.2, 17), (x, 17)), "#8a5434") for x in (11, 16, 21)]; i.flat(poly((5, 17.5), (18, 17.5), (18, 19), (5, 19)), "#8a5434"); i.fill(poly((10, 26), (23, 26), (23, 31), (10, 31)), "#c0402a"); [i.flat(seg(x1, y1, x2, y2, .9), "#ffd070") for x1, y1, x2, y2 in ((6, 2, 8, 6), (16, 1, 16, 5.5), (26, 2, 24, 6), (1, 9, 3.4, 11), (31, 9, 28.8, 11))]; O["might"] = i.line()
    i = Icon(); i.fill(poly((9, 13), (12, 7), (20, 5), (25, 10), (23, 16), (14, 18)), "#7a7f8c"); i.fill(poly((3, 5), (6, 3), (8, 6), (5, 8)) | poly((25, 21), (28, 19), (30, 23), (27, 24)), "#8a8f9c"); i.flat((np.abs(np.hypot((xx - 16) * .62, (yy - 13) * 1.5) - 8) < 1.1) & ((yy > 14) | (np.abs(xx - 16) > 9)), "#c48aff"); i.fill(poly((9, 25), (12, 22), (22, 22), (24, 25), (21, 30), (12, 30)), "#e0a884"); i.flat(seg(16, 18.5, 16, 21, 1), "#ecd4ff"); O["tele"] = i.line()
    i = Icon(); i.fill(poly((18, 1), (6, 17), (14, 17), (10, 31), (27, 12), (18, 12), (24, 1)), "#6a82ff"); i.flat(poly((18, 4), (10, 15), (17, 15), (14, 24), (22, 14), (15, 14), (20, 4)), "#e8f0ff"); O["volt"] = i.line()
    i = Icon(); [i.fill(poly(*[(16 + k * a, b) for a, b in q]), "#e8f2fa") for k in (-1, 1) for q in (((2, 12), (15, 3), (15, 9), (3, 17)), ((2, 17), (13, 11), (12, 16), (3, 21)), ((2, 21), (9, 18), (8, 22), (2, 25)))]; i.fill(poly((14, 8), (18, 8), (18.6, 26), (16, 30), (13.4, 26)), "#7ab4e0"); O["air"] = i.line()
    i = Icon(); h = np.hypot((xx - 16) * 1.05, (yy - 12)) < 9; b = poly((5, 31), (7, 23), (12, 20), (20, 20), (25, 23), (27, 31)); f = h | b; ch = ((xx // 4 + yy // 4) % 2 < 1); i.fill(f & (xx < 17), "#8ac4cc"); i.flat(f & (xx >= 17) & ch, "#e6fbff").flat(f & (xx >= 17) & ~ch, "#b9d3da"); i.flat(h & (np.abs(yy - 12) < 1.4) & (np.abs(np.abs(xx - 16) - 3.6) < 1.8), "#24414a"); O["veil"] = i.line()
    i = Icon(); i.fill(poly((2, 12), (8, 12), (14, 6), (14, 26), (8, 20), (2, 20)), "#d8584a"); [i.flat((np.abs(R(12, 16) - r) < 1.3) & (np.abs(np.arctan2(yy - 16, xx - 12)) < .85), c) for r, c in ((7, "#ffd8cc"), (12, "#ff9a86"), (17, "#d8584a"))]; O["sonic"] = i.line()
    i = Icon(); hx = lambda cx, cy, r: np.maximum(np.abs(xx - cx) * .866 + np.abs(yy - cy) * .5, np.abs(yy - cy)) < r; i.fill(hx(16, 16, 14), "#1f9a7a"); [i.fill(hx(16 + 8.6 * math.cos(a), 16 + 8.6 * math.sin(a), 3.9), "#62e6bc") for a in [k * math.pi / 3 + math.pi / 6 for k in range(6)]]; i.flat(hx(16, 16, 4), "#e6fff6"); O["ward"] = i.line()
    i = Icon(); ray = 9.2 + 5.6 * np.abs(np.cos(TH * 4)) ** 5; i.fill(RR < ray, "#c0306a"); i.flat(RR < ray * .82, "#ff7a3a").flat(RR < 7.4, "#ffc24a").flat(RR < 4.8, "#fffbe0"); O["nova"] = i.line()
    i = Icon(); i.fill(poly((16, 1), (28, 5), (28, 17), (16, 31), (4, 17), (4, 5)), "#8a98a4"); i.fill(poly((16, 5), (24, 8), (24, 16), (16, 25), (8, 16), (8, 8)), "#c4d0d8"); i.flat(poly((16, 5), (17.4, 5), (17.4, 24), (16, 25)), "#5a6670"); [i.flat(R(x, y) < 1.3, "#f4fafc") for x, y in ((6.6, 7), (25.4, 7), (6.6, 15), (25.4, 15), (16, 28))]; O["steel"] = i.line()
    i = Icon(); hrt = (R(10.5, 12) < 7) | (R(21.5, 12) < 7) | poly((4.6, 15), (27.4, 15), (16, 28.5)); i.fill(hrt, "#3faa4e"); i.flat(poly((14, 8), (18, 8), (18, 12), (22, 12), (22, 16), (18, 16), (18, 20), (14, 20), (14, 16), (10, 16), (10, 12), (14, 12)), "#eaffd8"); i.fill(poly((22, 8), (30, 1), (29, 9), (24, 11)), "#a8e86a"); O["mend"] = i.line()
    i = Icon(); wall = box(xx, yy, 14, 1, 31, 31); i.fill(wall, "#8a5a44"); i.flat(wall & ((yy % 6 < 1) | ((xx + (yy // 6) * 4) % 8 < 1)), "#5a3426"); f = (R(13, 8) < 5) | poly((8, 14), (18, 14), (24, 20), (23, 22), (17, 19), (17, 30), (8, 30)); i.fill(f, "#1fa8c4"); i.flat(f & (yy.astype(int) % 3 == 0), "#c8fbff"); O["phase"] = i.line()
    i = Icon(); i.fill(poly((3, 9), (8, 3), (12, 8), (20, 8), (24, 3), (29, 9), (28, 20), (22, 29), (10, 29), (4, 20)), "#8a2040"); i.flat(poly((8, 14), (14, 16), (13, 19), (8, 18)) | poly((24, 14), (18, 16), (19, 19), (24, 18)), "#ffd24a"); i.flat(poly((9, 22), (23, 22), (21, 27), (11, 27)), "#2a0816"); [i.flat(poly((x, 22), (x + 2.6, 22), (x + 1.3, 25)), "#fff2d8") for x in (9.6, 13, 16.4, 19.8)]; O["morph"] = i.line()
    i = Icon(); e2 = np.abs(yy - 16) < 9 * np.sqrt(np.maximum(0, 1 - ((xx - 16) / 15) ** 2)); i.fill(e2, "#f6ead2"); i.fill(R(16, 16) < 7.4, "#e8922a"); i.flat((np.abs(xx - 16) < 1.7) & (R(16, 16) < 6.6), "#1a1008"); i.flat(R(19, 13) < 1.5, "#ffffff"); [i.flat(seg(x1, y1, x2, y2, .8), "#ffc24a") for x1, y1, x2, y2 in ((16, 1, 16, 5), (5, 4, 7, 7), (27, 4, 25, 7), (16, 27, 16, 31), (5, 28, 7, 25), (27, 28, 25, 25))]; O["sense"] = i.line()
    i = Icon(); d = np.hypot((xx - 16) * .52 + (yy - 16) * .22, (yy - 16) * 1.5 - (xx - 16) * .5); i.fill((d < 8.4) & (d > 5), "#8a6aff"); i.flat((d < 7.2) & (d > 6.2), "#ffd0a0"); i.fill(RR < 6.6, "#0c0620"); i.flat((np.abs(RR - 6.6) < .9), "#d8c8ff"); i.fill((d < 8.4) & (d > 5) & (yy - 16 - (xx - 16) * .36 > 0) & (RR < 8), "#a88aff"); [i.fill(R(x, y) < 1.6, "#6a5a8a") for x, y in ((5, 5), (27, 27), (26, 5))]; O["grav"] = i.line()
    i = Icon(); [(i.fill((R(cx, 9) < 5.2) | poly((cx - 7, 30), (cx - 6, 18), (cx, 15.5), (cx + 6, 18), (cx + 7, 30)), c), i.flat(R(cx - 1.6, 8) < 1.2, l)) for cx, c, l in ((21.5, "#3f8af0", "#d8ecff"), (10.5, "#f0489a", "#ffe0f0"))]; O["twin"] = i.line()
    i = Icon()
    for k in range(6): a = k * math.pi / 3; c, q = math.cos(a), math.sin(a); L = lambda r, b: (16 + r * c - b * q, 16 + r * q + b * c); i.fill(path([L(2, 0), L(14, 0)], 1.5) | path([L(8, 0), L(12, 4)], 1.2) | path([L(8, 0), L(12, -4)], 1.2), "#9adcff")
    i.flat(np.maximum(np.abs(xx - 16), np.abs(yy - 16)) < 2.6, "#ffffff"); O["frost"] = i.line()
    i = Icon(); i.fill(poly((16, 0), (22, 8), (21, 12), (26, 9), (28, 19), (24, 28), (16, 31), (8, 28), (4, 19), (8, 11), (11, 14), (12, 6)), "#d8380c"); i.flat(poly((16, 8), (20, 15), (23, 15), (23, 23), (16, 30), (9, 23), (10, 17), (13, 18)), "#ff9a22"); i.flat(poly((16, 16), (20, 22), (19, 27), (16, 29.5), (13, 27), (12.6, 22)), "#fff0a0"); O["flame"] = i.line()
    i = Icon(); e = np.hypot((xx - 16) * 1.5, yy - 16) + 1.6 * np.sin(TH * 7); i.fill(e < 15, "#5aff3a"); i.flat(e < 11.6, "#1a2470"); sw = np.sin(TH * 2 + np.hypot((xx - 16) * 1.5, yy - 16) * .7); i.flat((e < 10.6) & (sw > .3), "#5a7af0").flat(e < 2.6, "#e8ffd8"); O["rift"] = i.line()
    i = Icon(); wr = poly((5, 10), (12, 4), (22, 4), (28, 10), (28, 20), (23, 25), (23, 30), (10, 30), (10, 24), (5, 19)); i.fill(wr, "#e9e2d2"); [i.flat(wr & (np.abs((yy - xx * .35) - k) < .8), "#a89c86") for k in (3, 8, 13, 18, 23)]; [i.flat(poly((x, 5), (x + 1.4, 5), (x + 1.4, 15), (x, 15)), "#7a6e5a") for x in (11, 16, 21)]; i.flat(poly((5, 15), (28, 15), (28, 17), (5, 17)), "#c8322a"); O["fists"] = i.line()
    i = Icon(); i.fill(poly((3, 5), (17, 5), (22, 10), (22, 28), (3, 28)), "#f2ecda"); i.fill(poly((17, 5), (22, 10), (17, 10)), "#c8b890"); [i.flat(box(xx, yy, 6, y, 18, y + 1.4), "#9a8f78") for y in (13, 17, 21)]; i.fill(R(23, 22) < 7, "#2f6ac0"); i.flat(poly((19, 22), (21, 20), (23, 22.4), (27, 18), (28.4, 19.6), (23, 25.6)), "#ffffff"); O["mission"] = i.line()
    i = Icon(); i.fill(poly((3, 9), (10, 9), (12, 6), (20, 6), (22, 9), (29, 9), (29, 26), (3, 26)), "#3a4450"); i.fill(R(16, 17) < 7, "#1a2026"); i.flat(R(16, 17) < 4.6, "#4a9ad8").flat(R(14, 15) < 1.4, "#ffffff"); i.flat(box(xx, yy, 5, 11, 8, 13), "#ff5a3a"); O["camera"] = i.line()
    i = Icon(); i.fill(R(16, 16) < 14, "#c8322a"); i.fill(R(16, 16) < 10, "#f2ecda"); i.fill(R(16, 16) < 6, "#c8322a"); i.flat(R(16, 16) < 2.4, "#ffd75a"); O["target"] = i.line()
    i = Icon(); i.fill(poly((14, 2), (18, 2), (19, 6), (23, 8), (26, 5), (29, 8), (26, 12), (30, 15), (30, 18), (26, 20), (28, 25), (25, 28), (21, 25), (18, 30), (14, 30), (13, 26), (9, 25), (5, 28), (3, 25), (6, 20), (2, 18), (2, 14), (6, 12), (4, 8), (7, 5), (11, 8)), "#8a96a0"); i.flat(R(16, 16) < 5, "#2a3038"); O["gear"] = i.line()
    return O
def icons():
    O = {}
    u, v = rot(35); i = Icon(); i.fill(box(u, v, -4.5, -9, 4.5, 10) | ((np.hypot(u, v - 10) < 4.5)), "#ff9d2e"); i.flat((np.hypot(u * 1.5, v - 3) < 3.2), "#fff0c0"); i.fill(box(u, v, -5.5, -11, 5.5, -7), "#b98a38"); i.fill(box(u, v, -2.5, -15, 2.5, -11), "#d6a549"); i.fill(box(u, v, -5.5, 7, 5.5, 9), "#b98a38"); i.flat(box(u, v, -3.2, -5, -2, 5), "#ffe0a0"); O["perennial"] = i.line()
    i = Icon(); w = np.sin(yy * .8) * 2; j = box(xx, yy, 7, 10, 25, 29); i.fill(j & (xx + w < 16), "#d42c86"); i.fill(j & (xx + w >= 16), "#1fae9d"); i.flat(j & (np.abs(xx + w - 16) < .8), "#2a1030"); i.flat(box(xx, yy, 9, 12, 10.6, 26), "#ffd0ea"); i.fill(box(xx, yy, 9, 5, 23, 10), "#6d7077")
    for yv in (12, 19, 26): i.flat(box(xx, yy, 6, yv, 26, yv + 1.2), "#3a3d44")
    for xv in (11, 20): i.flat(box(xx, yy, xv, 9, xv + 1.2, 30), "#3a3d44")
    O["wildtype"] = i.line()
    u, v = rot(-28); i = Icon(); i.fill(box(u, v, -4.5, -6, 4.5, 11) | (np.hypot(u, v - 10) < 4.5), "#d4ebe6"); i.fill((np.hypot((u - 1) * 1.5, v - 6) < 3.4) | (np.hypot((u + 1) * 1.6, v + 0) < 3), "#ff7f66"); i.flat(np.hypot((u - 1) * 2.4, v - 6) < 1.6, "#ffe9d6"); i.fill(box(u, v, -5.8, -12, 5.8, -6), "#efe6d0"); i.flat(box(u, v, -5.8, -8, 5.8, -7), "#b5342a"); i.flat(box(u, v, -3.4, -4, -2.4, 6), "#ffffff"); O["daylily"] = i.line()
    O.update(powers())
    i = Icon(); i.fill(box(xx, yy, 6, 3, 26, 29), "#efe6d0", .2); [i.flat(box(xx, yy, 9, y0, 23 - (y0 % 3), y0 + 1), "#8d8a80") for y0 in (7, 10, 13, 16)]; r = R(20, 23); i.fill(r < 5.5, "#3f8475"); i.flat(box(xx, yy, 18, 20, 19.2, 26) | box(xx, yy, 21, 20, 22.2, 26) | box(xx, yy, 18, 22.5, 22, 23.6), "#ffd98a"); O["permit"] = i.line()
    i = Icon(); i.fill(box(xx, yy, 6, 3, 26, 29), "#24544a"); i.fill(box(xx, yy, 24, 4, 27, 28), "#efe6d0"); i.fill(box(xx, yy, 6, 3, 9, 29), "#b98a38"); i.fill(R(17, 14) < 5, "#d6a549"); i.flat(R(17, 14) < 2, "#9ff0c8"); O["casebook"] = i.line()
    i = Icon(); i.fill(box(xx, yy, 3, 10, 29, 28), "#2f8f7a"); i.fill(box(xx, yy, 3, 10, 29, 13), "#d6a549"); i.fill(box(xx, yy, 11, 5, 21, 10) & ~box(xx, yy, 13, 7, 19, 10), "#b98a38"); [i.flat(box(xx, yy, a, 10, a + 2, 28), "#b98a38") for a in (6, 24)]; i.fill(box(xx, yy, 13, 15, 19, 26), "#ff9d2e"); i.flat(box(xx, yy, 14, 17, 15.4, 24), "#fff0c0"); i.fill(box(xx, yy, 14.4, 12.5, 17.6, 15), "#e8ecf0"); O["labkit"] = i.line()
    return {k: v.o for k, v in O.items()}
from .pack import POWERS
BARS = ["#5ad4ff", "#ff5a3a", "#ffb43c", "#e8443a", "#d8d2c0", "#5ddb7a"]    # energy, energy low, serum, target health, cooldown, own health
def glyphs(ic):
    """Private-use page U+E300. Rows 0-1 icons, rows 2-7 bars in five fill steps, last cells of row 7 are pips."""
    g = np.zeros((512, 512, 4)); C = 32
    def put(i, img): r, c = divmod(i, 16); g[r * C:(r + 1) * C, c * C:(c + 1) * C] = img
    def small(n, col): o = Icon(); (o.fill(poly(*[(16 + (14 if k % 2 == 0 else 6) * math.sin(k * math.pi / 5), 17 - (14 if k % 2 == 0 else 6) * math.cos(k * math.pi / 5)) for k in range(10)]), col) if n == "star" else o.fill((R(10.5, 12) < 7) | (R(21.5, 12) < 7) | poly((4.6, 15), (27.4, 15), (16, 28.5)), col) if n == "heart" else o.fill(poly((16, 1), (28, 5), (28, 17), (16, 31), (4, 17), (4, 5)), col).flat(poly(*[(16 + (7 if k % 2 == 0 else 3) * math.sin(k * math.pi / 5), 14 - (7 if k % 2 == 0 else 3) * math.cos(k * math.pi / 5)) for k in range(10)]), "#fff4c8")); return o.line().o
    for i, n in enumerate([*POWERS, "perennial", "wildtype", "daylily", "permit", "casebook"]): put(i, ic[n])
    put(25, small("star", "#ffc83c")); put(26, small("heart", "#e8443a")); put(27, small("badge", "#2f6ac0")); put(28, ic["fists"]); put(29, ic["mission"]); put(30, ic["target"]); put(31, small("star", "#5a5f6a"))
    for b, col in enumerate(BARS):
        for f in range(5):
            o = np.zeros((C, C, 4)); px(o, 0, 9, "#14161b", 16, 15); px(o, 0, 11, "#3b4048", 16, 11); w = f * 4
            if f: rm = ramp(col, 5); px(o, 0, 11, rm[2], w, 11); px(o, 0, 11, rm[4], w, 3); px(o, 0, 19, rm[1], w, 3)
            put(16 * (b + 2) + f, o)
        for k, x0 in ((5, 12), (6, 0)): o = np.zeros((C, C, 4)); px(o, x0, 9, "#d6a549", 4, 15); px(o, x0, 9, "#ffe0a0", 4, 3); put(16 * (b + 2) + k, o if k == 6 else np.roll(o, -12, 1))
    def pip(i, col, full):
        o = np.zeros((C, C, 4)); cx, cy = np.mgrid[0:C, 0:C][1] - 9.5, np.mgrid[0:C, 0:C][0] - 16.5; d = np.abs(cx) + np.abs(cy); o[d < 9] = [*hexc("#14161b"), 255]; m = d < 7; o[m] = [*hexc("#3b4048"), 255]; m &= cy > 7 - 14 * full; o[m] = [*hexc(col), 255]
        if full == 1: o[d < 3] = [255, 255, 255, 255]
        put(i, o)
    for i, (c, f) in enumerate((("#9db4ff", 1), ("#8a90a0", .66), ("#8a90a0", .33), ("#8a90a0", 0))): pip(120 + i, c, f)
    save_png(RP / "font" / "glyph_E3.png", g)
def defs():
    ic = icons(); glyphs(ic); tex = {}
    for k, v in ic.items():
        save_png(RP / f"textures/{NS}/items/{k}.png", v); tex[f"{NS}_{k}"] = {"textures": f"textures/{NS}/items/{k}"}; save_png(RP / f"textures/{NS}/ui/{k}.png", np.kron(v, np.ones((4, 4, 1))))
    write_json(RP / "textures" / "item_texture.json", {"resource_pack_name": "hothouse", "texture_name": "atlas.items", "texture_data": tex})
    HID = (*POWERS, "morph_beast", "morph_guise")
    def item(n, comp, icon=None): write_json(BP / "items" / f"{n}.json", {"format_version": "1.21.80", "minecraft:item": {"description": {"identifier": f"{NS}:{n}", "menu_category": {"category": "none" if n in HID else "equipment"}}, "components": {"minecraft:icon": f"{NS}_{icon or n}", "minecraft:display_name": {"value": f"item.{NS}:{n}.name"}, **comp}}})
    for n in ("perennial", "wildtype", "daylily"): item(n, {"minecraft:max_stack_size": 4, "minecraft:use_modifiers": {"use_duration": 1.6, "movement_modifier": .4}, "minecraft:use_animation": "none", "minecraft:glint": False, "minecraft:hand_equipped": True, "minecraft:cooldown": {"category": "hh_sap", "duration": 1.0}, "minecraft:tags": {"tags": ["hh:sap"]}})
    slow = dict(speed=1.0, air=1.0, phase=1.0, veil=.9, sense=.9, twin=.9, steel=.6, nova=.5, grav=.5, ward=.7)
    item("fists", {"minecraft:max_stack_size": 1, "minecraft:use_modifiers": {"use_duration": 3600, "movement_modifier": .6}, "minecraft:use_animation": "none", "minecraft:tags": {"tags": ["hh:power"]}, "minecraft:can_destroy_in_creative": False})
    for n in HID: item(n, {"minecraft:max_stack_size": 1, "minecraft:use_modifiers": {"use_duration": 3600, "movement_modifier": slow.get(n.split("_")[0], .75)}, "minecraft:use_animation": "none", "minecraft:hand_equipped": True, "minecraft:tags": {"tags": ["hh:power"]}, "minecraft:can_destroy_in_creative": False}, n.split("_")[0])
    for n in ("permit", "casebook", "labkit"): item(n, {"minecraft:max_stack_size": 1, "minecraft:tags": {"tags": ["hh:tool"]}})
    return len(ic)

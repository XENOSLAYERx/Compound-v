"""The city's building kit: 16px tiles and small models, drawn after photographs of Manhattan streets (studied, not copied).
Rule from the photos: windows are tall, narrow and close together, stone trims every opening, and the ground floor is busy."""
from .model import *
from .cast import Mat, rows, rect, dots, on, chain, SIDES, tones
from .vehicles import text, width
N = 16
yy, xx = np.mgrid[0:N, 0:N]
T, M, LIGHTS, NAMES = {}, [], {}, {}
def solid(c, var=.5, key=""):
    t = tones(c); n = value_noise(N, N, 3, (key, c)) + (rng((key, c, 1)).random((N, N)) - .5) * .5; o = np.zeros((N, N, 4)); o[..., 3] = 255; o[..., :3] = t[np.clip(np.round(2 + (n - .5) * 2 * var), 0, 4).astype(int)]; return o
# walls: name -> (colour, stone trim, pattern)
WALLS = dict(red=("#93402f", "#c9b48f", "brick"), brown=("#6d4334", "#a07a5c", "brick"), tan=("#b3946a", "#dccba4", "brick"), cream=("#cdbb96", "#e8dcc0", "brick"), soot=("#554a4c", "#8d8178", "brick"), white=("#c6c8c4", "#e6e6df", "brick"), lime=("#bdb39c", "#ddd3ba", "ashlar"), slate=("#6f747c", "#a3a8ad", "ashlar"), brownstone=("#7b4a36", "#9a6248", "ashlar"),
    coral=("#e08a74", "#f6e6d2", "stucco"), mint=("#8fcdb4", "#f2f0e2", "stucco"), butter=("#efcf86", "#fbf2dc", "stucco"), sky=("#8dbcd8", "#f2f4ee", "stucco"), chalk=("#ece7da", "#ffffff", "stucco"),
    timber=("#e6d8b8", "#5a3a26", "timber"), ochre=("#c98a3c", "#ecdcb8", "stucco"), rust=("#a8482f", "#ecdcc4", "stucco"), fjord=("#4f6f86", "#dfe4e2", "stucco"),
    tilew=("#dfe3e4", "#aab2b8", "tile"), tileg=("#8b939b", "#5d646c", "tile"), blush=("#d9b3ae", "#8a6a6c", "tile"), ink=("#3c4250", "#6d7686", "tile"))
def wall(n):
    c, tr, pat = WALLS[n]; b = hexc(c); o = np.zeros((N, N, 4)); o[..., 3] = 255; r = rng(n)
    if pat == "brick":
        bh, bw = 4, 8
        for j in range(4):
            off = (j % 2) * 4
            for i in range(-1, 3):
                k = r.random(); col = mix(b, [0, 0, 0], .13) if k < .28 else mix(b, [255, 236, 200], .1) if k > .74 else b; y0, x0 = j * 4, i * 8 + off
                for y in range(3):
                    for x in range(7): 0 <= x0 + x < N and o.__setitem__((y0 + y, x0 + x, slice(0, 3)), mix(col, [255, 240, 210], .09) if y == 0 else mix(col, [0, 0, 0], .07) if y == 2 else col)
        m = o[..., :3].sum(-1) == 0; o[m, :3] = mix(b, [32, 24, 28], .3)
    elif pat == "stucco":
        o[..., :3] = solid(c, .28, n)[..., :3]; [px(o, int(r.integers(14)), int(r.integers(16)), mix(b, [255, 255, 255], .14), 2, 1) for _ in range(5)]; [px(o, int(r.integers(14)), int(r.integers(16)), mix(b, [40, 30, 40], .12), 2, 1) for _ in range(4)]
    elif pat == "timber":
        o[..., :3] = solid(c, .25, n)[..., :3]; t = tones(tr); px(o, 0, 0, t[2], 16, 2); px(o, 0, 0, t[3], 16, 1); px(o, 0, 0, t[2], 2, 16); px(o, 0, 0, t[3], 1, 16); [px(o, 2 + i, 15 - i, t[2], 2, 1) for i in range(13)]
    elif pat == "tile":
        o[..., :3] = b
        for y in range(4):
            for x in range(4): q = r.random(); px(o, x * 4, y * 4, mix(b, [255, 255, 255], .12) if q > .7 else mix(b, [0, 0, 0], .06) if q < .25 else b, 4, 4)
        o[3::4, :, :3] = mix(b, [20, 26, 34], .2); o[:, 3::4, :3] = mix(b, [20, 26, 34], .2)
    else:
        o[..., :3] = solid(c, .35, n)[..., :3]
        for y in (7, 15): o[y, :, :3] = mix(b, [20, 18, 24], .32); o[(y + 1) % 16, :, :3] = mix(b, [255, 250, 230], .16)
        for y0, x0 in ((0, 15), (8, 7)): o[y0:y0 + 7, x0, :3] = mix(b, [20, 18, 24], .28)
    return o
def stone(o, c, y, h):
    t = tones(c); px(o, 0, y, t[2], 16, h); px(o, 0, y, t[4], 16, 1); px(o, 0, y + h - 1, t[1], 16, 1); return o
GLASS = dict(d=("#26323f", "#4c6072"), l=("#e0a045", "#ffdf94"))
def sash(kind, top, frame):
    """One half of a tall double-hung window. kind: d dark, l lit, c curtain, b blind."""
    lo, hi = GLASS["l" if kind == "l" else "d"]; f = tones(frame); o = np.zeros((N, N, 4)); o[..., 3] = 255; v = (yy + (0 if top else 16)) / 32
    if kind == "l": v = 1 - v
    for i in range(4): m = (v * 4).astype(int) == i; o[m, :3] = mix(hexc(hi), hexc(lo), i / 3)
    if kind != "l":
        q = (xx + yy + (0 if top else 16)) % 32; m = (q > 14) & (q < 19); o[m, :3] = mix(hexc(hi), [214, 232, 240], .42)
    if kind == "c": [px(o, x, 0, "#cfc4ae" if x % 2 else "#b5a88f", 1, 16) for x in ((2, 3, 4, 11, 12, 13) if top else (2, 3, 12, 13))]
    if kind == "b" and top: [px(o, 2, y, "#d8d2c2" if y % 2 else "#a59f90", 12, 1) for y in range(2, 13)]
    if kind == "l" and not top: px(o, 9, 6, "#a8642a", 4, 10); px(o, 10, 3, "#a8642a", 2, 3)
    px(o, 0, 0, f[2], 2, 16); px(o, 14, 0, f[1], 2, 16); px(o, 0, 0, f[3], 1, 16)
    if top: px(o, 0, 0, "#17151a", 16, 1); px(o, 0, 1, f[1], 16, 1); px(o, 2, 14, f[3], 12, 1); px(o, 2, 15, f[1], 12, 1)
    else: px(o, 2, 0, f[1], 12, 1); px(o, 0, 14, f[3], 16, 1); px(o, 0, 15, f[1], 16, 1)
    return o
def curtain(c, kind, metal):
    b = hexc(c); o = np.zeros((N, N, 4)); o[..., 3] = 255; mt = tones(metal)
    if kind == "s": o[..., :3] = mix(b, [12, 16, 24], .5); o[5, :, :3] = mix(b, [12, 16, 24], .3)
    else:
        for y in range(N): o[y, :, :3] = mix(mix(b, [255, 255, 255], .24), mix(b, [10, 20, 34], .22), y / 15)
        m = ((xx + yy) % 16 > 5) & ((xx + yy) % 16 < 9); o[m, :3] = mix(b, [235, 245, 250], .4)
        if kind == "l": o[..., :3] = o[..., :3] * .35 + hexc("#ffd98c") * .65; px(o, 1, 2, "#fff3cf", 14, 1)
    px(o, 0, 0, mt[2], 1, 16); px(o, 8, 0, mt[1], 1, 16); px(o, 0, 0, mt[3], 16, 1); return o
def road(marks=None, key="r"):
    o = solid("#404147", .3, key); r = rng(key)
    if marks:
        for x, y, w, h, c in marks:
            for j in range(h):
                for i in range(w): r.random() > .035 and 0 <= x + i < 16 and 0 <= y + j < 16 and px(o, x + i, y + j, c)
    return o
WHT, YEL = "#d9d8d0", "#dfae35"
def tiles():
    T.clear(); LIGHTS.clear()
    for n, (c, tr, p) in WALLS.items():
        w = wall(n); T["w_" + n] = w; T["li_" + n] = stone(w.copy(), tr, 10, 6); T["si_" + n] = stone(w.copy(), tr, 0, 4); px(T["si_" + n], 0, 4, mix(hexc(c), [0, 0, 0], .4), 16, 1); b = solid(tr, .3, n); stone(b, tr, 0, 4); stone(b, tr, 11, 5); T["st_" + n] = b
    for f, col in (("w", "#ddd8ca"), ("k", "#35343a")):
        for k in "dlcb": T[f"win{f}_{k}t"], T[f"win{f}_{k}b"] = sash(k, 1, col), sash(k, 0, col)
        for h in "tb": LIGHTS[f"win{f}_l{h}"] = 7
    for n, c, m in (("blue", "#4f86ad", "#aab4bc"), ("green", "#5b9a92", "#8a979a"), ("bronze", "#6a5644", "#9a7c4c")):
        for k in "vsl": T[f"cw_{n}_{k}"] = curtain(c, k, m)
        LIGHTS[f"cw_{n}_l"] = 7
    d = solid("#4a4f55", .4, "deco"); [px(d, x, 0, "#c79a45", 1, 16) for x in (2, 13)]; [px(d, 7 - i, 3 + i, "#c79a45", 2 + 2 * i, 1) for i in range(5)]; [px(d, 7 - i, 11 + i, "#8a939a", 2 + 2 * i, 1) for i in range(4)]; T["deco"] = d
    # ground
    T["asphalt"] = road(); T["asphalt2"] = road(None, "r2"); px(T["asphalt2"], 3, 0, "#2c2d32", 1, 9); px(T["asphalt2"], 4, 8, "#2c2d32", 7, 1); px(T["asphalt2"], 10, 9, "#2c2d32", 1, 7)
    yel = [(0, 5, 16, 2, YEL), (0, 9, 16, 2, YEL)]; tr = lambda q: [(b, a, h, w, c) for a, b, w, h, c in q]
    for n, q in (("yellow", yel), ("dash", [(3, 7, 10, 2, WHT)]), ("edge", [(0, 7, 16, 2, WHT)])): T[n + "_x"], T[n + "_z"] = road(q, n), road(tr(q), n + "z")
    T["zebra_x"] = road([(0, 2, 16, 5, WHT), (0, 10, 16, 5, WHT)], "zx"); T["zebra_z"] = road([(2, 0, 5, 16, WHT), (10, 0, 5, 16, WHT)], "zz"); T["stop_x"] = road([(0, 4, 16, 8, WHT)], "sx"); T["stop_z"] = road([(4, 0, 8, 16, WHT)], "sz")
    mh = road(None, "mh"); [px(mh, x, y, "#1f2025" if (x + y) % 3 else "#5d6068") for x in range(16) for y in range(16) if math.hypot(x - 7.5, y - 7.5) < 6]; [px(mh, x, y, "#6f727a") for x in range(16) for y in range(16) if 5.6 < math.hypot(x - 7.5, y - 7.5) < 6.8]; T["manhole"] = mh
    s = solid("#a9a69c", .35, "sw"); px(s, 0, 0, "#85827a", 16, 1); px(s, 0, 0, "#85827a", 1, 16); px(s, 1, 1, "#bcb9af", 15, 1); T["sidewalk"] = s; q = s.copy(); [px(q, x, y, "#6e6b66", w, h) for x, y, w, h in ((4, 5, 2, 1), (11, 9, 1, 1), (7, 12, 2, 2), (12, 3, 1, 2))]; T["sidewalk2"] = q; c = solid("#8b8d91", .4, "cb"); px(c, 0, 0, "#b4b6b9", 16, 2); px(c, 0, 12, "#5f6166", 16, 1); T["curb"] = c
    g = solid("#9a978e", .3, "gr"); [px(g, x, y, "#26262b", 2, 1) for x in range(1, 15, 3) for y in range(1, 15, 2)]; T["grating"] = g
    T["roof_tar"] = solid("#38363a", .5, "tar"); a = solid("#a4a7a9", .4, "sil"); px(a, 0, 7, "#83868a", 16, 1); T["roof_silver"] = a
    p = solid("#b9b3a5", .3, "pv"); [px(p, x, y, "#8c877b", 1 if a else 8, 8 if a else 1) for a, x, y in ((0, 0, 0), (0, 8, 8), (1, 0, 0), (1, 8, 8), (1, 8, 0), (1, 0, 8))]; T["paver"] = p
    w = np.zeros((N, N, 4)); w[..., 3] = 255
    for x in range(16): w[:, x, :3] = tones("#7d5b3d")[[3, 2, 2, 1][x % 4]]
    [px(w, 0, y, "#4c4a4c", 16, 1) for y in (3, 11)]; [px(w, 0, y + 1, "#2f2d30", 16, 1) for y in (3, 11)]; T["tank"] = w
    sh = solid("#8f959b", .2, "shut"); [px(sh, 0, y, "#6d737a", 16, 1) for y in range(1, 16, 3)]; [px(sh, 0, y, "#b9bfc5", 16, 1) for y in range(2, 16, 3)]; T["shutter"] = sh; gf = sh.copy()
    for i in range(16): y = int(8 + 4 * math.sin(i * .8)); px(gf, i, y - 1, "#e0457a", 1, 3); px(gf, i, (y + 6) % 16, "#35b8c4", 1, 2)
    T["shutter_tag"] = gf; ply = solid("#2f5f4a", .3, "ply"); px(ply, 0, 0, "#254c3b", 1, 16); px(ply, 0, 15, "#254c3b", 16, 1); T["shed"] = ply
    dr = solid("#3a2c26", .2, "door"); [(px(dr, x, y, "#57443a", 5, 6), px(dr, x + 1, y + 1, "#2b201b", 4, 5)) for x in (2, 9) for y in (1, 9)]; px(dr, 0, 0, "#1b1512", 1, 16); T["door_b"] = dr.copy(); px(T["door_b"], 13, 2, "#d9a53a", 1, 2); dt = dr.copy(); px(dt, 2, 1, "#ffd98c", 5, 8); px(dt, 9, 1, "#ffd98c", 5, 8); T["door_t"] = dt; LIGHTS["door_t"] = 5
    T["steel"] = solid("#8e3b2c", .3, "steel"); px(T["steel"], 0, 0, "#a94a38", 3, 16); px(T["steel"], 13, 0, "#6d2a20", 3, 16); [px(T["steel"], x, y, "#c46a55") for x in (1, 14) for y in (2, 8, 13)]
    gz = np.zeros((N, N, 4)); gz[:] = [168, 208, 220, 52]; [px(gz, x, y, "#eef8fb", 2, 1, a=120) for x, y in ((4, 11), (6, 9), (8, 7), (10, 5), (9, 11), (11, 9), (13, 7))]; T["glazing"] = gz
    # billboards: 64x48 pictures cut into twelve blocks
    for n, art in BOARDS.items():
        big = np.zeros((48, 64, 4)); big[..., 3] = 255; art(big)
        for j in range(3):
            for i in range(4): T[f"bb_{n}_{i}{j}"] = big[j * 16:j * 16 + 16, i * 16:i * 16 + 16]; LIGHTS[f"bb_{n}_{i}{j}"] = 11
def bg(o, a, b):
    for y in range(48): o[y, :, :3] = mix(hexc(a), hexc(b), (y // 4) / 11)
def b_halcyon(o): bg(o, "#0f3b36", "#3f9a80"); [px(o, 31 - w, 30 - h, c, 2 * w + 2, 1) for h, w, c in ((i, int(7 * math.sin((i + 2) / 22 * 3.1)), "#ffd98a" if i % 3 else "#fff3cf") for i in range(22))]; px(o, 31, 30, "#d9a53a", 2, 5); text(o, "HALCYON", 4, 37, "#fff3cf", 2, False)
def b_cola(o):
    bg(o, "#b3202a", "#6d0f1c"); [px(o, 6 + i, int(10 + 5 * math.sin(i / 8)), "#f8e6c8", 1, 3) for i in range(52)]; text(o, "SAP", 6, 20, "#fff3d6", 3); text(o, "COLA", 6, 38, "#ffc04a", 1); px(o, 48, 14, "#3a1410", 9, 26); px(o, 50, 8, "#3a1410", 5, 7); px(o, 50, 6, "#e3b23a", 5, 2); px(o, 48, 22, "#f8e6c8", 9, 8); px(o, 49, 15, "#8a3a22", 1, 24)
def b_news(o): bg(o, "#14264a", "#2f63b0"); px(o, 0, 30, "#e8e8e2", 64, 9); text(o, "ORCHARD 9", 5, 6, "#ffffff", 1); text(o, "LIVE", 40, 14, "#ff4a3a", 1); text(o, "HERO SAVES BUS", 5, 32, "#14264a", 1); [px(o, 6 + i * 5, 28 - h, "#7fb4f0", 3, h) for i, h in enumerate((6, 10, 8, 14, 9, 5))]; text(o, "WEATHER 61", 5, 41, "#ffd98a")
def b_show(o): bg(o, "#2b1145", "#c2307a"); [px(o, x, 0, "#ffd45e", 2, 2) or px(o, x, 46, "#ffd45e", 2, 2) for x in range(0, 64, 5)]; text(o, "MIDNIGHT", 0, 8, "#ffe9b0", 2); text(o, "GARDEN", 8, 22, "#ffffff", 2); text(o, "NOW PLAYING", 10, 37, "#ffd45e")
BOARDS = dict(halcyon=b_halcyon, cola=b_cola, news=b_news, show=b_show)
SHOPS = {  # name: (words, background, lettering, awning)
    "deli": ("BODEGA", "#a8241d", "#ffe9b0", "red"), "suds": ("LAUNDRY", "#1f6f96", "#ffffff", "blue"), "pizza": ("PIZZA", "#f0ead8", "#c2281f", "red"), "books": ("BOOKS", "#23493a", "#f4dfa8", "green"), "diner": ("DINER", "#1b1d26", "#ff5a7a", "black"), "barber": ("BARBER", "#f0ead8", "#23437a", "blue"), "pharm": ("PHARMACY", "#eef2ee", "#1f8a4c", "green"), "flower": ("FLOWERS", "#e8d3da", "#8a2a56", "green"), "tools": ("HARDWARE", "#e0a92c", "#241c14", "black"), "music": ("RECORDS", "#3a1f56", "#ffc23d", "black"), "noodle": ("NOODLES", "#c2281f", "#ffe07a", "red"), "bar": ("TAVERN", "#1d1712", "#6fe08a", "black"), "coffee": ("COFFEE", "#3b2a20", "#f4e6cc", "green"), "bakery": ("BAKERY", "#f4e2c0", "#8a4a22", "red"), "halcyon": ("HALCYON", "#24544a", "#ffd98a", None), "engine": ("ENGINE 9", "#a8241d", "#ffe9b0", None), "police": ("POLICE", "#1f3f86", "#ffffff", None), "hospital": ("HOSPITAL", "#eef2f2", "#c2281f", None), "subway": ("SUBWAY", "#1b1d22", "#ffffff", None), "theatre": ("ORPHEUM", "#7a1424", "#ffe07a", None), "hotel": ("HOTEL", "#1d1b24", "#ff4a6a", None), "lab": ("UNIT 9", "#2f3a3c", "#7ff0c8", None), "bank": ("SAVINGS", "#4a4436", "#e8c978", None), "garage": ("GARAGE", "#e0a92c", "#1c1c20", None)}
def signs():
    """Three blocks per sign at 32px, so letters stay readable from the kerb."""
    out = {}
    for n, (w, bgc, fg, _) in SHOPS.items():
        o = np.zeros((32, 96, 4)); o[..., 3] = 255; o[..., :3] = hexc(bgc); t = tones(bgc); k = 3 if width(w, 3) <= 90 else 2; x, y = (96 - width(w, k)) // 2, (32 - 5 * k) // 2; px(o, 0, 0, t[4], 96, 2); px(o, 0, 30, t[0], 96, 2); px(o, 0, 0, t[3], 2, 32); px(o, 94, 0, t[1], 2, 32); text(o, w, x + 1, y + 1, mix(hexc(bgc), [0, 0, 0], .55), k); text(o, w, x, y, fg, k); out[n] = [o[:, i * 32:i * 32 + 32] for i in range(3)]
    return out
FLIGHT = -1
def models():
    M.clear(); I, IL, G = Mat("#2f3036", plate=True, noise=.3), Mat("#4c4e55", noise=.3), lambda c: Mat(c, noise=.3)
    def B(n, col=None, light=0, name=None): m = Model("block." + n, 1, (2, 2, .5), square=True); m.bone("b", (0, 0, 0)); M.append((n, m, col, light)); return m
    # fire escape: grate floor and railing in one cell, ladder flight running through the cells above
    def deck(m): m.box("b", 0, 0, 0, 16, 1, 16, Mat("#3a3b42", on(("up", "down"), lambda c, o: [o.__setitem__((slice(None), x), 0) for x in range(1, 16, 3)]), noise=.2))
    def rail(m): m.box("b", 0, 14, -7.4, 16, 1.2, 1.2, I); m.box("b", 0, 8, -7.4, 16, .8, .8, I); [m.box("b", x, 1, -7.4, .8, 13, .8, I) for x in (-7.5, -2.5, 2.5, 7.5)]
    def side(m, s): m.box("b", s * 7.4, 14, 0, 1.2, 1.2, 15, I); m.box("b", s * 7.4, 8, 0, .8, .8, 15, I); [m.box("b", s * 7.4, 1, z, .8, 13, .8, I) for z in (-2, 3)]
    def flight(m, s):
        for z in (-4.4, 3.4): m.cube("b", (-.8, 8 - 11.3, z - .5), (1.6, 22.6, 1), I, rot=(0, 0, FLIGHT * s * 45), pivot=(0, 8, z))
        [m.box("b", s * (-6 + i * 4), 1.4 + i * 4, -.5, 4, .8, 7, IL) for i in range(4)]
    stepc = ([-8, 0, -8], [16, 8, 16]); deckc = ([-8, 0, -8], [16, 1, 16])
    m = B("fe_deck", deckc); deck(m); rail(m)
    for s, n in ((-1, "r"), (1, "l")): m = B(f"fe_end_{n}", deckc); deck(m); rail(m); side(m, s); m = B(f"fe_up_{n}", stepc); deck(m); rail(m); side(m, s); flight(m, -s); m = B(f"fe_run_{'l' if n == 'r' else 'r'}", stepc); flight(m, -s)
    m = B("fe_rail", ([-8, 0, -8], [16, 16, 1])); rail(m)
    # cornices
    for n, c in (("brown", "#6a4030"), ("copper", "#5d9a84"), ("cream", "#d8c9a4"), ("black", "#33323a")):
        C = Mat(c, plate=True, noise=.25); m = B("cor_" + n, ([-8, 0, -4], [16, 16, 12])); m.box("b", 0, 0, 6, 16, 9, 4, C); m.box("b", 0, 0, 3.4, 16, 2, 2, C); [m.box("b", x, 3, 1, 3, 7, 8, C) for x in (-5, 3)]; m.box("b", 0, 10, 1.4, 16, 2, 13, C); m.box("b", 0, 12, .4, 16, 3, 15, C); m.box("b", 0, 15, -.2, 16, 1, 16, C)
    # awnings and other things that hang off a wall
    for n, a, b in (("red", "#b5281f", "#f0e6d0"), ("green", "#23663f", "#f0e6d0"), ("blue", "#23558f", "#f0e6d0"), ("black", "#26262d", "#26262d")):
        st = lambda c, o, a=a, b=b: [px(o, x, 0, tones(a if (x // 4) % 2 == 0 else b)[{"up": 3, "north": 2}.get(c["face"], 1)], 1, c["h"]) for x in range(c["w"])]; m = B("awn_" + n, ([-8, 8, 0], [16, 4, 8])); m.cube("b", (-8, 13, -9.5), (16, 1, 18.4), Mat(a, st), rot=(-28, 0, 0), pivot=(0, 14, 8)); m.box("b", 0, 2.4, -7.6, 16, 5, 1, Mat(a, st))
    m = B("ac", ([-6, 2, -2], [12, 8, 10])); W = Mat("#c9cac4", plate=True, noise=.3); m.box("b", 0, 1, 3, 12, 8, 10, W, faces={"north": W.but(decal=lambda c, o: [px(o, 1, y, "#6e7072", 10, 1) for y in range(1, 7, 2)])})
    for nn, nc, nd in (("neon_b", "#3fb4ff", "#12283a"), ("neon_g", "#4dff9a", "#123224"), ("neon_y", "#ffd23f", "#3a2c10")):
        m = B(nn, None, 11); m.box("b", 0, 0, 0, 2, 16, 12, Mat("#1a1a20", noise=.2)); [m.box("b", x, 1, 0, 1, 14, 9, Mat(nc, on(("east", "west"), lambda c, o, nd=nd: o.__setitem__((slice(4, 10), slice(2, 7)), hexc(nd).tolist() + [255])), glow=True, noise=0)) for x in (-1.4, 1.4)]
    # laboratory pieces: a bank of screens and a three-block culture tube with a figure curled up inside
    SC = Mat("#20262e", on("north", lambda c, o: (px(o, 1, 1, "#0f3a36", c["w"] - 2, c["h"] - 2, True), [px(o, 2 + i, 3 + int(2.4 + 2.2 * math.sin(i * 1.3)), "#7ff0c8", 1, 1, True) for i in range(c["w"] - 4)], px(o, 2, c["h"] - 3, "#ffb43a", 3, 1, True), px(o, 6, c["h"] - 3, "#ff4fae", 2, 1, True))), noise=.2)
    m = B("screens", ([-8, 0, -4], [16, 16, 12]), 9); m.box("b", 0, 0, 2, 15, 6, 10, Mat("#3a424c", plate=True)); m.box("b", 0, 6, -1.6, 15, 1.2, 5, Mat("#59636e", on("up", lambda c, o: [px(o, x, y, ("#7ff0c8", "#ffb43a", "#e8ecf0")[(x + y) % 3]) for x in range(2, 13, 2) for y in (1, 3)]), plate=True)); m.box("b", -3.8, 7.4, 3, 7.4, 7, 1.4, SC, rot=(-8, 0, 0)); m.box("b", 3.8, 7.4, 3, 7.4, 7, 1.4, SC, rot=(-8, 0, 0))
    for nn, cc, lt in (("tube_a", "#ffa62e", "#ffe2a0"), ("tube_w", "#ff4aae", "#7ff5e6"), ("tube_d", "#ff7a4a", "#ffe0b0")):
        liq = lambda c, o, cc=cc, lt=lt: ([px(o, x, y, lt, 1, 1, a=190) for x, y in ((2, 3), (5, 9), (8, 5), (3, 13))]); FG = Mat("#2b2230", noise=.3)
        m = B(nn, ([-7, 0, -7], [14, 16, 14]), 10); GLS = Mat(cc, liq, alpha=96, noise=0); BR = Mat("#b98a38", plate=True, noise=.3); m.box("b", 0, 0, 0, 14, 3, 14, BR); m.box("b", 0, 3, 0, 11, 13, 11, GLS); m.box("b", 0, 5, .6, 5, 9, 4, FG); m.box("b", 0, 6, -2.4, 5, 4, 4, FG); m.box("b", 0, 13, -.4, 5, 3, 5, FG)
        m = B(nn + "2", ([-7, 0, -7], [14, 16, 14]), 10); m.box("b", 0, 0, 0, 11, 12, 11, GLS); m.box("b", 0, 0, -.6, 5, 3, 5, FG); m.box("b", 0, 12, 0, 14, 4, 14, BR); m.box("b", 4, 13, 0, 3, 3, 3, Mat(lt, glow=True))
    m = B("rail", ([-8, 0, 5], [16, 16, 3])); [m.box("b", 0, y, 6.4, 16, 1.4, 1.4, P2) for P2 in (Mat("#5d8a7c", plate=True, noise=.2),) for y in (6, 13)]; [m.box("b", x, 0, 6.4, 1.6, 13, 1.6, Mat("#4a7264", plate=True, noise=.2)) for x in (-7, 0)]
    m = B("neon", None, 11); K = Mat("#1a1a20", noise=.2); m.box("b", 0, 0, 0, 2, 16, 12, K); R = Mat("#ff3a5c", glow=True, noise=0); [m.box("b", x, 1, 0, 1, 14, 9, Mat("#ff3a5c", on(("east", "west"), lambda c, o: o.__setitem__((slice(4, 10), slice(2, 7)), hexc("#2a1420").tolist() + [255])), glow=True, noise=0)) for x in (-1.4, 1.4)]
    # street furniture
    P = Mat("#5b6068", plate=True, noise=.2); m = B("pole", ([-1.5, 0, -1.5], [3, 16, 3])); m.box("b", 0, 0, 0, 2.4, 16, 2.4, P); m = B("pole_base", ([-3, 0, -3], [6, 16, 6])); m.box("b", 0, 0, 0, 7, 3, 7, P); m.box("b", 0, 3, 0, 4.6, 4, 4.6, P); m.box("b", 0, 7, 0, 2.4, 9, 2.4, P)
    m = B("cobra", None, 15); m.box("b", 0, 0, 0, 2.4, 7, 2.4, P); m.cube("b", (-.9, 6, -11), (1.8, 1.8, 11.6), P, rot=(20, 0, 0), pivot=(0, 7, 0)); m.box("b", 0, 9.6, -13.4, 1.8, 1.6, 7, P); m.box("b", 0, 9, -17.6, 5, 2.4, 8, Mat("#8a9097", plate=True)); m.box("b", 0, 7.9, -17.4, 4, 1.4, 6, Mat("#fff1c4"))
    m = B("mast"); m.box("b", 0, 11, 0, 16, 2, 2, P); m = B("mast_end"); m.box("b", 0, 0, 0, 2.4, 16, 2.4, P); m.box("b", -4, 11, 0, 9, 2, 2, P); m = B("mast_end_l"); m.box("b", 0, 0, 0, 2.4, 16, 2.4, P); m.box("b", 4, 11, 0, 9, 2, 2, P)
    for k, lit in enumerate(("r", "y", "g")):
        Y = Mat("#e0a81e", plate=True, noise=.2); cs = [("#ff3a2a", "#5a1a14"), ("#ffc23d", "#5a4414"), ("#3af08a", "#14502c")]; m = B("signal_" + lit, None, 7); m.box("b", 0, 11, 0, 16, 2, 2, P); dec = lambda c, o, k=k: [px(o, 2, 1 + i * 5, a if i == k else b, 3, 3) for i, (a, b) in enumerate(cs)]
        m.box("b", 0, -5, 0, 7, 16, 6, Y, faces={"north": Y.but(decal=dec), "south": Y.but(decal=dec)}); [m.box("b", 0, y, s * 4, 5, 1, 2.4, Y) for y in (0, 5, 10) for s in (-1, 1)]
    for n in STREETS:
        S = Mat("#1f7a4c", on(("north", "south"), lambda c, o, n=n: (px(o, 0, 0, "#dfeee4", c["w"], 1), px(o, 0, 8, "#dfeee4", c["w"], 1), text(o, n, (c["w"] - width(n)) // 2, 2, "#ffffff"))), noise=0); m = B("st_" + n.lower().replace(" ", "")); m.box("b", 0, 0, 0, 2.4, 16, 2.4, P); m.box("b", 0, 4, 0, 29, 9, 1, S); m.box("b", 0, 4, 0, 3, 9, 1.8, P)
    m = B("oneway"); m.box("b", 0, 0, 0, 2.4, 16, 2.4, P); m.box("b", 0, 4, -1.6, 30, 9, .8, Mat("#17171b", on(("north", "south"), lambda c, o: (px(o, 1, 1, "#f2f2ec", 26, 7), [px(o, 26 + i, i, "#f2f2ec", 1, 9 - 2 * i) for i in range(4)], text(o, "ONEWAY", 3, 2, "#17171b"))), noise=0))
    m = B("hydrant", ([-4, 0, -4], [8, 13, 8])); HK, HS = Mat("#26272d", plate=True, noise=.3), Mat("#c3c8cc", plate=True, noise=.2); m.box("b", 0, 0, 0, 7, 2, 7, HK); m.box("b", 0, 2, 0, 5, 7, 5, HK); m.box("b", 0, 9, 0, 6, 1, 6, HS); m.box("b", 0, 10, 0, 4, 2, 4, HS); m.box("b", 0, 12, 0, 2, 1, 2, HS); m.box("b", 0, 5, 0, 9, 3, 3, HS); m.box("b", 0, 4.6, -3, 3.6, 3.6, 2, HS)
    m = B("mailbox", ([-6, 0, -6], [12, 16, 12])); U = Mat("#23499a", plate=True, noise=.2); m.box("b", 0, 3, 0, 11, 10, 11, U, faces={"north": U.but(decal=lambda c, o: (px(o, 1, 1, "#132a5c", 9, 2), px(o, 3, 5, "#e8ecf2", 5, 3)))}); m.box("b", 0, 13, 0, 11, 2, 8, U); m.box("b", 0, 15, 0, 11, 1, 5, U); [m.box("b", x, 0, z, 2, 3, 2, U) for x in (-4, 4) for z in (-4, 4)]
    m = B("steam_pipe", ([-5, 0, -5], [10, 16, 10])); m.box("b", 0, 0, 0, 9, 16, 9, Mat("#f08a2a", on(SIDES, lambda c, o: [px(o, 0, y, "#f2efe6", 9, 4) for y in (4, 12)]), noise=.2)); m = B("steam_top", ([-5, 0, -5], [10, 10, 10])); m.box("b", 0, 0, 0, 9, 8, 9, Mat("#f08a2a", on(SIDES, lambda c, o: px(o, 0, 3, "#f2efe6", 9, 3)), noise=.2)); m.box("b", 0, 8, 0, 10.6, 1.6, 10.6, Mat("#33343a", on("up", lambda c, o: px(o, 2, 2, "#121216", 7, 7))))
    m = B("globe", ([-3, 0, -3], [6, 16, 6]), 12); GN = Mat("#2c5a48", plate=True, noise=.2); m.box("b", 0, 0, 0, 4, 3, 4, GN); m.box("b", 0, 3, 0, 2, 6, 2, GN); m.box("b", 0, 9, 0, 6, 6, 6, Mat("#6fe0a0", rows(3, 3, "#f4fff4"))); m.box("b", 0, 15, 0, 3, 1, 3, GN)
    m = B("seat", ([-8, 0, -6], [16, 8, 12])); WD = Mat("#7a4f30", plate=True, noise=.4); [m.box("b", 0, 7, z, 16, 1.4, 2.6, WD) for z in (-5, -1.8, 1.4)]; [m.box("b", 0, y, 5, 16, 2.6, 1.4, WD, rot=(12, 0, 0)) for y in (10, 13.4)]; [m.box("b", x, 0, -.6, 1.6, 7, 11, I) for x in (-6, 6)]; [m.box("b", x, 7, 5.4, 1.6, 9, 1.4, I) for x in (-6, 6)]
    m = B("shelter"); m.box("b", 0, 12, 0, 16, 2, 26, Mat("#3a3d45", plate=True)); m.box("b", 0, 11.4, 0, 15, .7, 20, Mat("#dff0f4", glow=True)); m = B("bags", ([-7, 0, -7], [14, 10, 14])); BG = Mat("#26262d", fold=.6); [m.box("b", x, 0, z, w, h, w, BG) for x, z, w, h in ((-3, 1, 8, 8), (4, 3, 7, 6), (3, -4, 7, 7), (-4, -5, 6, 5))]; [m.box("b", x, h, z, 2, 2, 2, BG) for x, z, h in ((-3, 1, 8), (3, -4, 7))]
    m = B("bin", ([-5, 0, -5], [10, 14, 10])); MN = Mat("#3f6b52", on(SIDES, lambda c, o: [px(o, x, 1, "#22382c", 1, c["h"] - 2) for x in range(1, c["w"], 2)]), plate=True); m.box("b", 0, 0, 0, 10, 13, 10, MN, faces={"up": Mat("#1c2420")}); m.box("b", 0, 12, 0, 11, 1.6, 11, Mat("#2f5340", on(("up", "down"), lambda c, o: o.__setitem__((slice(2, 9), slice(2, 9)), 0))))
    m = B("vent", ([-7, 0, -7], [14, 12, 14])); V = Mat("#a7adb2", plate=True, noise=.3); m.box("b", 0, 0, 0, 14, 10, 14, V.but(decal=on(SIDES, lambda c, o: [px(o, 1, y, "#6a7076", 12, 1) for y in (2, 4, 6)]))); m.box("b", 0, 10, 0, 10, 1.4, 10, Mat("#3a3e44", on("up", lambda c, o: (px(o, 4, 0, "#8a9096", 2, 10), px(o, 0, 4, "#8a9096", 10, 2)))))
    # the lab table: big enough to lay a person on, one block of a two-block table
    ST = Mat("#c6d0d2", plate=True, noise=.2); m = B("table_head", ([-8, 0, -8], [16, 13, 16])); m.box("b", 0, 10, 0, 15, 2, 16, ST); m.box("b", 0, 12, 0, 13, 1.6, 16, G("#2f7a6a")); m.box("b", 0, 13, -4, 9, 1.4, 5, G("#e8ecea")); [m.box("b", x, 0, 2, 2, 10, 2, IL) for x in (-5, 5)]; [m.box("b", s * 7.6, 12, 3, 1, 3, 3, Mat("#8a4a2a", plate=True)) for s in (-1, 1)]; m.box("b", 0, 3, 2, 12, 1.4, 3, IL)
    m = B("table_foot", ([-8, 0, -8], [16, 13, 16])); m.box("b", 0, 10, 0, 15, 2, 16, ST); m.box("b", 0, 12, 0, 13, 1.6, 16, G("#2f7a6a")); [m.box("b", x, 0, -2, 2, 10, 2, IL) for x in (-5, 5)]; [m.box("b", s * 7.6, 12, -3, 1, 3, 3, Mat("#8a4a2a", plate=True)) for s in (-1, 1)]; m.box("b", 0, 3, -2, 12, 1.4, 3, IL)
    m = B("drip", ([-3, 0, -3], [6, 16, 6]), 8); m.box("b", 0, 0, 0, 8, 1, 8, IL); m.box("b", 0, 1, 0, 1.4, 27, 1.4, ST); m.box("b", 0, 27, 0, 12, 1, 1, ST); [m.box("b", x, 19, 0, 4, 7, 3, Mat(c, glow=True)) for x, c in ((-4.4, "#ff3fae"), (4.4, "#ffa62e"))]; m = B("lamp_lab", None, 15); m.box("b", 0, 8, 0, 2, 8, 2, IL); m.box("b", 0, 4, 0, 14, 4, 14, ST); m.box("b", 0, 3, 0, 11, 1, 11, Mat("#fff8e0", glow=True))
    m = B("neon_h", None, 10); m.box("b", 0, 6, 7, 16, 3, 1.4, Mat("#ff5a7a", glow=True, noise=0)); return M
STREETS = ("ORCHARD", "MERCER", "GREENE", "CANAL", "VINE", "1 AV", "2 AV", "PARK AV", "3 AV")

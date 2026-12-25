"""Bone and cube builder. Each cube face gets its own painted region in a packed atlas, at DENS pixels per unit."""
import math
import numpy as np
from .core import *

FACES = ("north", "south", "east", "west", "up", "down")
LIGHT = dict(up=.17, north=.05, south=-.02, east=-.05, west=-.05, down=-.22)

class Mat:
    """Surface recipe. pattern(ctx, idx) may shift the shade index; decal(ctx, rgba) paints last."""
    def __init__(self, base, grain=.10, cell=3, ao=.13, pattern=None, decal=None, glow=False, spec=0, alpha=255):
        self.base, self.grain, self.cell, self.ao = base, grain, cell, ao
        self.pattern, self.decal, self.glow, self.spec, self.alpha = pattern, decal, glow, spec, alpha
        self.ramp = ramp(base, 7)
    def but(self, **k):
        d = dict(base=self.base, grain=self.grain, cell=self.cell, ao=self.ao, pattern=self.pattern, decal=self.decal,
                 glow=self.glow, spec=self.spec, alpha=self.alpha)
        d.update(k); return Mat(**d)
    def paint(self, ctx):
        w, h, f = ctx["w"], ctx["h"], ctx["face"]
        y, x = np.mgrid[0:h, 0:w]
        s = np.full((h, w), .5 + LIGHT[f])
        s += (value_noise(w, h, self.cell, (ctx["key"], 1)) - .5) * self.grain * 2
        s += (rng((ctx["key"], 2)).random((h, w)) - .5) * self.grain * .8
        if f not in ("up", "down") and h > 3:
            s += np.linspace(.09, -.11, h)[:, None]
        if self.ao and min(w, h) >= 4:
            e = np.minimum.reduce([x, w - 1 - x, y, h - 1 - y])
            s -= np.where(e == 0, self.ao, 0)
            if f in ("north", "south", "east", "west"): s[1, 1:-1] += .07      # caught light under the top edge
        if self.spec: s += np.where((x + y * .6) % max(w, 6) < 1.3, self.spec, 0)
        if self.pattern: s = self.pattern(ctx, s, x, y)
        q = np.clip(np.round(s * 6), 0, 6).astype(int)
        out = np.zeros((h, w, 4)); out[..., :3] = self.ramp[q]
        out[..., 3] = EMISSIVE_A if self.glow else self.alpha
        if self.decal: self.decal(ctx, out)
        return out

def px(out, x, y, col, w=1, h=1, glow=False, a=255):
    H, W = out.shape[:2]
    x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(W, int(x + w)), min(H, int(y + h))
    if x1 > x0 and y1 > y0:
        out[y0:y1, x0:x1, :3] = hexc(col) if isinstance(col, str) else col
        out[y0:y1, x0:x1, 3] = EMISSIVE_A if glow else a

class Model:
    def __init__(self, name, dens=2, bounds=(3, 3, 1.2), square=False):
        self.square = square
        self.name, self.dens, self.bounds, self.bones, self.order, self._n = name, dens, bounds, {}, [], 0
    def bone(self, name, pivot, parent=None, rot=None):
        self.bones[name] = dict(name=name, pivot=list(pivot), parent=parent, rot=rot, cubes=[], locs={})
        self.order.append(name); return self
    def loc(self, bone, name, pos): self.bones[bone]["locs"][name] = list(pos); return self
    def cube(self, bone, origin, size, mat, inflate=0, rot=None, pivot=None, faces=None, skip=()):
        self._n += 1
        self.bones[bone]["cubes"].append(dict(o=list(origin), s=list(size), mat=mat, inf=inflate, rot=rot,
                                              pivot=pivot, faces=faces or {}, skip=skip, id=self._n))
        return self
    def box(self, bone, cx, y, cz, w, h, d, mat, **k):
        return self.cube(bone, (cx - w / 2, y, cz - d / 2), (w, h, d), mat, **k)
    def mirror(self, src, dst, **k):
        """Copies cubes from a right-side bone to its left twin."""
        for c in self.bones[src]["cubes"]:
            c = dict(c); c["o"] = [-c["o"][0] - c["s"][0], *c["o"][1:]]
            if c["rot"]: c["rot"] = [c["rot"][0], -c["rot"][1], -c["rot"][2]]
            if c["pivot"]: c["pivot"] = [-c["pivot"][0], *c["pivot"][1:]]
            sw = dict(east="west", west="east")
            c["faces"] = {sw.get(f, f): m for f, m in c["faces"].items()}
            c["skip"] = tuple(sw.get(f, f) for f in c["skip"])
            self._n += 1; c["id"] = self._n
            self.bones[dst]["cubes"].append(c)
        return self

    def _regions(self):
        out = []
        for bn in self.order:
            for c in self.bones[bn]["cubes"]:
                w, h, d = c["s"]
                for f in FACES:
                    if f in c["skip"]: continue
                    fw, fh = {"north": (w, h), "south": (w, h), "east": (d, h), "west": (d, h)}.get(f, (w, d))
                    if fw <= 0 or fh <= 0: continue
                    out.append(dict(c=c, f=f, bone=bn, w=max(1, round(fw * self.dens)), h=max(1, round(fh * self.dens))))
        return out
    def _pack(self, regs):
        area = sum((r["w"] + 1) * (r["h"] + 1) for r in regs)
        W = 32
        while W * W < area: W *= 2
        while True:
            for H in ((W,) if self.square else (W // 2, W)):
                x = y = rowh = 0; ok = True
                for r in sorted(regs, key=lambda r: (-r["h"], -r["w"])):
                    if x + r["w"] > W: x, y, rowh = 0, y + rowh + 1, 0
                    if y + r["h"] > H or r["w"] > W: ok = False; break
                    r["x"], r["y"] = x, y; x += r["w"] + 1; rowh = max(rowh, r["h"])
                if ok: return W, H
            W *= 2
    def build(self):
        regs = self._regions(); W, H = self._pack(regs)
        tex = np.zeros((H, W, 4)); uvs = {}
        for r in regs:
            c, f = r["c"], r["f"]; mat = c["faces"].get(f, c["mat"])
            ctx = dict(w=r["w"], h=r["h"], face=f, key=(self.name, c["id"], f), bone=r["bone"], size=c["s"], d=self.dens)
            tex[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]] = mat.paint(ctx)
            uvs.setdefault(c["id"], {})[f] = dict(uv=[r["x"], r["y"]], uv_size=[r["w"], r["h"]])
        bones = []
        for bn in self.order:
            b = self.bones[bn]; o = dict(name=bn, pivot=b["pivot"])
            if b["parent"]: o["parent"] = b["parent"]
            if b["rot"]: o["rotation"] = b["rot"]
            cs = []
            for c in b["cubes"]:
                q = dict(origin=[round(v, 3) for v in c["o"]], size=c["s"], uv=uvs[c["id"]])
                if c["inf"]: q["inflate"] = c["inf"]
                if c["rot"]: q["rotation"] = c["rot"]; q["pivot"] = c["pivot"] or [c["o"][i] + c["s"][i] / 2 for i in range(3)]
                cs.append(q)
            if cs: o["cubes"] = cs
            if b["locs"]: o["locators"] = b["locs"]
            bones.append(o)
        geo = {"description": {"identifier": f"geometry.{NS}.{self.name}", "texture_width": W, "texture_height": H,
               "visible_bounds_width": self.bounds[0], "visible_bounds_height": self.bounds[1],
               "visible_bounds_offset": [0, self.bounds[2], 0]}, "bones": bones}
        return geo, tex
    def emit(self, folder="entity", tex=None):
        geo, img = self.build()
        write_json(RP / "models" / folder / f"{self.name.replace('.', '_')}.geo.json",
                   {"format_version": "1.16.0", "minecraft:geometry": [geo]})
        path = f"textures/{NS}/{folder}/{(tex or self.name).replace('.', '_')}"
        save_png(RP / f"{path}.png", img)
        return path

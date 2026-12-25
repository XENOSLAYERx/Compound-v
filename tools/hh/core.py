"""Shared helpers: paths, JSON output, deterministic noise, colour ramps."""
import json, re, zlib
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
RP = ROOT / "resource_pack"
BP = ROOT / "behavior_pack"
NS = "hh"

def rng(key):
    return np.random.default_rng(zlib.crc32(str(key).encode()))

def norm(v):
    """Molang numbers always get a leading zero; '.5' is not safe across parsers."""
    if isinstance(v, str) and re.search(r"(math|query|variable|temp)\.", v): return re.sub(r"(?<![\w.])\.(\d)", r"0.\1", v)
    if isinstance(v, dict): return {k: norm(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [norm(x) for x in v]
    return v

def write_json(path, data):
    data = norm(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

def save_png(path, arr):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").save(path, optimize=False)

def hexc(h):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)

def mix(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t

def ramp(base, n=5):
    """Hue-shifted ramp: shadows lean blue-violet, lights lean warm."""
    b = hexc(base) if isinstance(base, str) else np.asarray(base, float)
    dark, light = mix(b * 0.42, [38, 28, 62], 0.25), mix(b, [255, 240, 208], 0.42)
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(mix(dark, b, t * 2) if t < .5 else mix(b, light, (t - .5) * 2))
    return np.array(out)

def value_noise(w, h, cell, key):
    r = rng(key)
    gw, gh = int(np.ceil(w / cell)) + 2, int(np.ceil(h / cell)) + 2
    g = r.random((gh, gw))
    y, x = np.mgrid[0:h, 0:w] / cell
    xi, yi = x.astype(int), y.astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx
    b = g[yi + 1, xi] * (1 - fx) + g[yi + 1, xi + 1] * fx
    return a * (1 - fy) + b * fy

EMISSIVE_A = 26   # entity_emissive_alpha: low alpha glows, 255 is lit normally

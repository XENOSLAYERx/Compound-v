#!/usr/bin/env python3
"""Checks every reference between the files of both packs. Exits 1 on any problem. It cannot see how anything looks."""
import json, re, sys; from pathlib import Path; from collections import Counter
ROOT = Path(__file__).resolve().parents[1]; RP, BP = ROOT / "resource_pack", ROOT / "behavior_pack"; bad, n = [], Counter(); sys.path.insert(0, str(ROOT / "tools"))
def need(c, *m): n["checks"] += 1; c or bad.append(" ".join(map(str, m)))
J = {}
for p in [*RP.rglob("*.json"), *BP.rglob("*.json")]:
    try: J[p] = json.loads(p.read_text())
    except Exception as e: bad.append(f"{p.relative_to(ROOT)}: {e}")
def of(base, sub): return {p: v for p, v in J.items() if (base / sub) in p.parents}
def walk(v):
    yield v
    for c in (v.values() if isinstance(v, dict) else v if isinstance(v, list) else ()): yield from walk(c)
def strings(v): return (x for x in walk(v) if isinstance(x, str))
ours = lambda s: s.startswith(("hh:", "animation.hh", "controller.", "geometry.hh", "hh."))
geo = {g["description"]["identifier"]: g for v in of(RP, "models").values() for g in v["minecraft:geometry"]}
anim = {k: a for v in of(RP, "animations").values() for k, a in v["animations"].items()}; ctl = {k: a for v in of(RP, "animation_controllers").values() for k, a in v["animation_controllers"].items()}
rc = {k: a for v in of(RP, "render_controllers").values() for k, a in v["render_controllers"].items()}; part = {v["particle_effect"]["description"]["identifier"]: v for v in of(RP, "particles").values()}
snd = json.loads((RP / "sounds/sound_definitions.json").read_text())["sound_definitions"]; tex = lambda t: any((RP / (t + e)).exists() for e in (".png", ".tga", ".jpg"))
# client entities and everything they name
cl, bones_of = {}, lambda g: {b["name"] for b in geo[g].get("bones", [])}
for p, v in of(RP, "entity").items():
    d = v["minecraft:client_entity"]["description"]; i = d["identifier"]; cl[i] = d
    for g in d.get("geometry", {}).values(): need(g in geo, i, "geometry", g)
    for t in d.get("textures", {}).values(): need(tex(t) or not t.startswith("textures/hh"), i, "texture", t)
    for a in d.get("animations", {}).values(): need(a in anim or a in ctl or not ours(a), i, "animation", a)
    for r in d.get("render_controllers", []): r = r if isinstance(r, str) else next(iter(r)); need(r in rc or "hh" not in r, i, "render controller", r)
    for e in d.get("particle_effects", {}).values(): need(e in part or not ours(e), i, "particle", e)
    for s in d.get("sound_effects", {}).values(): need(s in snd or not ours(s), i, "sound", s)
    have = set().union(*[bones_of(g) for g in d.get("geometry", {}).values() if g in geo] or [set()]); names = d.get("animations", {})
    for a in d.get("scripts", {}).get("animate", []): a = a if isinstance(a, str) else next(iter(a)); need(a in names, i, "animate list names unknown", a)
    for k, a in names.items():
        for s in ctl.get(a, {}).get("states", {}).values():
            for q in s.get("animations", []): q = q if isinstance(q, str) else next(iter(q)); need(q in names, i, a, "plays unknown", q)
            for t in s.get("transitions", []): need(next(iter(t)) in ctl[a]["states"], a, "goes to unknown state", t)
        if a in anim and have and not k.startswith("fx"): need(set(anim[a].get("bones", {})) & have or not anim[a].get("bones"), i, a, "moves no bone of the model")
        for e in walk(anim.get(a, {})):
            if isinstance(e, dict) and "effect" in e: need(e["effect"] in d.get("particle_effects", {}) or e["effect"] in d.get("sound_effects", {}), i, a, "effect", e["effect"])
# server entities
props = {}
for p, v in of(BP, "entities").items():
    e = v["minecraft:entity"]; i = e["description"]["identifier"]; g = e.get("component_groups", {}); ev = e.get("events", {}); props[i] = e["description"].get("properties", {}); need(i in cl or i.startswith("minecraft:"), i, "has no client entity")
    for k, b in ev.items():
        for x in walk(b):
            if isinstance(x, dict):
                for c in x.get("component_groups", []) if isinstance(x.get("component_groups"), list) else []: need(c in g, i, k, "component group", c)
                for q in x.get("set_property", {}): need(q in props[i], i, k, "property", q)
    for x in walk([e.get("components", {}), g]):
        if isinstance(x, dict) and isinstance(x.get("event"), str) and x["event"].startswith("hh:"): need(x["event"] in ev, i, "event", x["event"])
        if isinstance(x, dict) and isinstance(x.get("table"), str) and x["table"].startswith("loot_tables/hh"): need((BP / x["table"]).exists(), i, "loot", x["table"])
for i in cl: need(i in props or i.startswith("minecraft:"), i, "has no server entity")
# blocks, items, words
tt = J[RP / "textures/terrain_texture.json"]["texture_data"]; it = J[RP / "textures/item_texture.json"]["texture_data"]; blocks, items = {}, {}
for f in (tt, it):
    for k, v in f.items():
        for t in strings(v): need(tex(t) or not t.startswith("textures/hh"), "atlas", k, t)
for p, v in of(BP, "blocks").items():
    b = v["minecraft:block"]; i = b["description"]["identifier"]; blocks[i] = b
    for c in walk(b):
        if isinstance(c, dict):
            g = c.get("minecraft:geometry"); g = g.get("identifier") if isinstance(g, dict) else g; g and need(g in geo or g.startswith("minecraft:"), i, "geometry", g)
            for m in c.get("minecraft:material_instances", {}).values(): isinstance(m, dict) and "texture" in m and need(m["texture"] in tt, i, "texture", m["texture"])
for p, v in of(BP, "items").items():
    b = v["minecraft:item"]; i = b["description"]["identifier"]; items[i] = b; ic = b["components"].get("minecraft:icon"); ic = ic if isinstance(ic, str) else (ic or {}).get("textures", {}).get("default"); need(ic in it, i, "icon", ic)
words = {}
for p in (BP, RP): words |= {l.split("=", 1)[0]: 1 for l in (p / "texts/en_US.lang").read_text().splitlines() if "=" in l}
for i in blocks: need(f"tile.{i}.name" in words, i, "has no name")
for i in items: need(any(k in words for k in (f"item.{i}", f"item.{i}.name")) or "minecraft:display_name" in items[i]["components"], i, "has no name")
for i in props: i.startswith("hh:") and need(f"entity.{i}.name" in words, i, "has no name")
# particles and sounds
for i, v in part.items(): t = v["particle_effect"]["description"]["basic_render_parameters"]["texture"]; need(tex(t) or not t.startswith("textures/hh"), i, "texture", t)
for i, v in part.items():
    for x in walk(v):
        if isinstance(x, dict) and isinstance(x.get("effect"), str): need(x["effect"] in part, i, "child", x["effect"])
        if isinstance(x, dict) and "direction" in x and "mode" in x: need(x["mode"] in ("custom", "derive_from_velocity"), i, "direction mode", x["mode"])
for i, v in snd.items():
    for s in v["sounds"]: s = s if isinstance(s, str) else s["name"]; need((RP / (s + ".ogg")).exists() or not ours(i), i, "sound file", s)
# structures: every block they hold must exist, with states it really has
from hh import nbt
used = Counter()
for p in (BP / "structures").rglob("*.mcstructure"):
    s = nbt.load(p.read_bytes()); n["structures"] += 1; pal = s["structure"]["palette"]["default"]["block_palette"] if s["structure"]["palette"] else []
    for b in pal:
        i = str(b["name"]); used[i] += 1
        if i.startswith("hh:"):
            need(i in blocks, p.name, "block", i); d = blocks.get(i, {}).get("description", {}); known = set(d.get("states", {})) | {s for t in d.get("traits", {}).values() for s in t.get("enabled_states", [])}
            need(all(k in known or k.replace("minecraft:", "") in {x.replace("minecraft:", "") for x in known} for k in b["states"]), p.name, i, dict(b["states"]), known)
# scripts
def calls(code):
    """(function, [argument texts]) for the calls that name an effect, sound, pose or act."""
    for m in re.finditer(r"(?<![\w.])(fx|line|sound|ding|pose|holdPose|act)\(", code):
        if code[max(0, m.start() - 9):m.start()].endswith("function "): continue
        d, q, cur, out, i = 1, "", "", [], m.end()
        while d and i < len(code):
            c = code[i]; i += 1
            if q: q = "" if c == q and code[i - 2] != "\\" else q
            elif c in "\"'`": q = c
            elif c in "([{": d += 1
            elif c in ")]}": d -= 1
            if not d: break
            if c == "," and d == 1 and not q: out.append(cur); cur = ""
            else: cur += c
        yield m[1], [*out, cur]
def names(arg):
    """String values an argument can take; the changing part of a template becomes \0. Nothing when it is computed elsewhere."""
    arg = re.sub(r"""[!=]==?\s*["'][^"']*["']""", "", arg); arg = re.sub(r"""\[\s*["'][^"']*["']\s*\]""", "", arg) if "?" in arg and "[" in arg and "pick" not in arg else arg
    out = [re.sub(r"\$\{[^}]*\}", "\0", x) for x in re.findall(r"`([^`]*)`", arg)]; arg = re.sub(r"`[^`]*`", "", arg); out += [("\0" if pre else "") + q + ("\0" if plus else "") for pre, q, plus in re.findall(r"""(\+\s*)?["']([^"']*)["'](\s*\+)?""", arg)]; return [x for x in out if x]
def reads(v):
    """Variables an effect expects from the caller: read somewhere, never set by a curve or its own expressions, and with no fallback."""
    t = json.dumps(v); mine = {k.split(".")[-1] for k in v["particle_effect"].get("curves", {})} | set(re.findall(r"v(?:ariable)?\.(\w+)\s*=[^=]", t)); used = set(re.findall(r"\bv(?:ariable)?\.(\w+)(?!\s*\?\?)", t))
    return {x for x in used - mine if not x.startswith(("particle_", "emitter_")) and not re.search(rf"v(?:ariable)?\.{x}\s*\?\?", t)}
acts = {x for v in props.values() for x in (v.get("hh:act", {}).get("values", []) if isinstance(v, dict) and isinstance(v.get("hh:act"), dict) else [])}
js = {p: p.read_text() for p in (BP / "scripts").rglob("*.js")}; ids = set(props) | set(blocks) | set(items) | set(part) | {q for v in props.values() for q in v} | {k for p, v in of(BP, "entities").items() for k in v["minecraft:entity"].get("events", {})}
structs = {"hh:" + p.stem for p in (BP / "structures").rglob("*.mcstructure")}; own = set(re.findall(r'"(hh:[\w.]+)"', (ROOT / "tools/hh/blocks.py").read_text())) | {"hh:found", "hh:stats", "hh:dev"}
saved = {i for t in js.values() for i in re.findall(r'(?:DynamicProperty|[sS]ave|load|store|read)\w*\(\s*["`](hh:[\w.]+)', t)}    # names the scripts save things under
for p, t in js.items():
    code = re.sub(r"(?m)^\s*//.*$", "", t); r = p.relative_to(BP)
    for i in set(re.findall(r'["`](hh:[a-z0-9_.]+)["`]', code)): need(i in ids or i in structs or i in own or i in saved or i[-1] == "_" and any(k.startswith(i) for k in ids | structs) or f'startsWith("{i}")' in code, r, "id", i)
    for i in set(re.findall(r'["`](animation\.hh\.[\w.]+)["`]', code)): need(i in anim, r, "animation", i)
    for a, m in re.findall(r'import\s*\{([^}]*)\}\s*from\s*"(\.[^"]+)"', code):
        f = (p.parent / m).resolve(); need(f in js, r, "imports missing file", m); src = js.get(f, "")
        for x in a.split(","):
            x = x.split(" as ")[0].strip(); x and need(re.search(rf"export\s+(?:async\s+)?(?:const|let|function\*?|class)\s+{re.escape(x)}\b|export\s+(?:const|let)[^;\n]*[,\s]{re.escape(x)}\s*=|export\s*\{{[^}}]*\b{re.escape(x)}\b", src), r, "imports", x, "which is not exported by", m)
    for fn, args in calls(code):
        lits = names(args[1]) if len(args) > 1 else []
        for i in lits:
            pat = re.compile(re.escape(i).replace(re.escape("\0"), r"[\w.]*") + "$"); hit = lambda pre, pool: [k for k in pool if pat.match(k[len(pre):]) and k.startswith(pre)]
            if fn in ("sound", "ding"): need(hit("hh.", snd), r, "sound", i.replace("\0", "*"))
            elif fn in ("pose", "holdPose"): need(hit("animation.hh.", anim), r, "pose", i.replace("\0", "*"))
            elif fn in ("fx", "line"):
                got = hit("hh:", part); need(got, r, "particle", i.replace("\0", "*")); v = args[3 if fn == "fx" else 4] if len(args) > (3 if fn == "fx" else 4) else "{}"
                if got and len(got) == 1 and "\0" not in i and v.strip().startswith("{") and not re.search(r"\.\.\.(?!dir\()", v):    # a value the effect reads but the call leaves out would be zero in game
                    have = set(re.findall(r"[{,]\s*(\w+)\s*(?=[:,}])", re.sub(r"\([^()]*(?:\([^()]*\)[^()]*)*\)", "", v))) | ({"dx", "dy", "dz"} if "...dir(" in v or fn == "line" else set()) | ({"len"} if fn == "line" else set()); miss = reads(part[got[0]]) - have; need(not miss, r, i, "is called without", sorted(miss))
            elif fn == "act": need(i in acts, r, "act", i)
# manifests, and nothing in the packs that should not ship
a, b = J[RP / "manifest.json"], J[BP / "manifest.json"]; dep = [d for d in b["dependencies"] if d.get("uuid") == a["header"]["uuid"]]; need(dep and dep[0]["version"] == a["header"]["version"], "behaviour pack does not depend on this resource pack")
uu = [m["uuid"] for v in (a, b) for m in [v["header"], *v["modules"]]]; need(len(set(uu)) == len(uu), "a uuid is used twice")
from PIL import Image
for p in RP.rglob("*"):
    if p.suffix in (".jpg", ".jpeg", ".webp"): need(False, "photo format in the pack:", p.relative_to(ROOT))
    if p.suffix == ".png": w, h = Image.open(p).size; n["texture_pixels"] += w * h; need(max(w, h) <= 1024, p.relative_to(ROOT), f"is {w}x{h}")
quads = {i: sum(len([1 for f in c["uv"]]) if isinstance(c.get("uv"), dict) else 6 for q in g.get("bones", []) for c in q.get("cubes", [])) for i, g in geo.items()}
print(json.dumps(dict(checks=n["checks"], json=len(J), models=len(geo), animations=len(anim), particles=len(part), sounds=len(snd), blocks=len(blocks), entities=len(props), structures=n["structures"], texture_memory_mb=round(n["texture_pixels"] * 4 / 1e6, 1), heaviest_model=max(quads.items(), key=lambda q: q[1]))))
for x in list(dict.fromkeys(bad))[:80]: print("BAD", x[:300])
print(f"{len(set(bad))} problems"); sys.exit(bool(bad))

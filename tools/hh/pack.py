"""Manifests, icon, language, scripts and archives."""
import shutil, zipfile
from .core import *
from . import blocks
VER, ENGINE = [0, 2, 0], [1, 26, 70]
U = dict(bh="6b0f4a52-6f0e-4d1c-9a87-3f3b5f1c7a11", bm="b1f3e6b8-0a64-4f7e-8a39-54c7d2f0e912", bs="0f6de1c4-8b7a-4b52-a1d3-92e6b7c4d813", rh="d94a1f0b-27c5-4e8d-b6f2-1a7e8c3d5f14", rm="4c8e2b7d-93f1-4a06-8d5c-e7b1f2a9c615")
POWERS = dict(heat="Heat Vision", speed="Super Speed", might="Super Strength", tele="Telekinesis", volt="Lightning", air="Flight", veil="Invisibility", sonic="Sonic Scream", ward="Force Field", nova="Energy Blast", steel="Metal Skin", mend="Healing", phase="Phasing", morph="Shapeshifting", sense="Super Senses", grav="Gravity Control", twin="Duplication", frost="Ice", flame="Fire", rift="Teleportation")
ITEMS = dict(perennial="Compound X", wildtype="Compound X Wild", daylily="Compound X Flash", **POWERS, morph_beast="Shapeshifting: Beast", morph_guise="Shapeshifting: Disguise", fists="Bare Hands", permit="Building Permit", casebook="Casebook", labkit="Laboratory Kit")
ENT = dict(citizen="Citizen", runner="Bindweed Runner", halyard="Halyard", tungsten="Tungsten", dummy="Training Dummy", afterimage="Afterimage", rubble="Rubble", cage="Cage", chunk="Street Chunk", dome="Force Field", decoy="Decoy", double="Double", subject_zombie_perennial="Bulwark", subject_zombie_wildtype="Breach", subject_zombie_daylily="Cinder", subject_wolf_perennial="Direhide", subject_wolf_wildtype="Splitback", subject_wolf_daylily="Emberhound", subject_skeleton_perennial="Longwatch", subject_skeleton_wildtype="Fourblade", subject_skeleton_daylily="Pyre",
    subject_human_perennial="Ironwood", subject_human_wildtype="Shatter", subject_human_daylily="Candle", vehicle_taxi="Taxi", vehicle_sedan="Sedan", vehicle_police="Police Car", vehicle_suv="SUV", vehicle_van="Delivery Van", vehicle_ambulance="Ambulance", vehicle_engine="Fire Engine", vehicle_bus="City Bus")
TEXT = {"action.hh.grab": "Grab", "action.hh.drop": "Let go", "action.hh.examine": "Experiment", "action.hh.drive": "Drive", "action.hh.talk": "Talk", "action.hh.help": "Help up", "action.hh.decide": "Decide"}
def manifests():
    head = lambda n, d, u: {"name": n, "description": d, "uuid": u, "version": VER, "min_engine_version": ENGINE}; meta = {"authors": ["HOTHOUSE"], "license": "All rights reserved"}
    write_json(BP / "manifest.json", {"format_version": 2, "header": head("HOTHOUSE (behaviour)", "An original superpowered New York. Turn on together with the HOTHOUSE resources.", U["bh"]), "modules": [{"type": "data", "uuid": U["bm"], "version": VER}, {"type": "script", "language": "javascript", "uuid": U["bs"], "version": VER, "entry": "scripts/main.js"}], "dependencies": [{"uuid": U["rh"], "version": VER}, {"module_name": "@minecraft/server", "version": "2.12.0"}, {"module_name": "@minecraft/server-ui", "version": "2.4.0"}], "metadata": meta})
    write_json(RP / "manifest.json", {"format_version": 2, "header": head("HOTHOUSE (resources)", "Models, animations, particles, textures and sound for HOTHOUSE.", U["rh"]), "modules": [{"type": "resources", "uuid": U["rm"], "version": VER}], "metadata": meta})
def icon():
    """Pack icon: an amber ampoule in a glasshouse gable at dusk."""
    N = 64; y, x = np.mgrid[0:N, 0:N]; o = np.zeros((N, N, 4)); o[..., 3] = 255; sky = ramp("#c2563a", 9); o[..., :3] = sky[np.clip((y // 8) + ((x + y) % 2) * (y % 8 > 4), 0, 7)]
    r = rng("icon")
    for i in range(9): h = int(r.integers(14, 34)); o[N - h:, i * 7:i * 7 + 7, :3] = hexc("#2a2036"); [o.__setitem__((slice(N - h + 3 + k * 5, N - h + 5 + k * 5), slice(i * 7 + 2 + (k % 2) * 2, i * 7 + 3 + (k % 2) * 2), slice(0, 3)), hexc("#ffcf6a")) for k in range(5) if N - h + 5 + k * 5 < N]
    gable = (np.abs(x - 31.5) < (y - 8) * .9) & (y > 8) & (np.abs(x - 31.5) < 22); o[gable & (y < 58), :3] = mix(o[gable & (y < 58), :3], hexc("#2f8f7a"), .72); edge = gable & ((np.abs(np.abs(x - 31.5) - (y - 8) * .9) < 2) | (np.abs(x - 31.5) > 19.5) | (y > 55)) & (y < 58); o[edge, :3] = hexc("#e0ac3e")
    v = (np.abs(x - 31.5) < 6) & (y > 24) & (y < 50); o[v, :3] = hexc("#ff9d2e"); o[(np.abs(x - 28) < 1) & (y > 27) & (y < 46), :3] = hexc("#fff0c0"); o[(np.hypot(x - 32, (y - 40) * .8) < 3.4), :3] = hexc("#fff6d2")
    for a, b, w in ((20, 24, 7), (15, 20, 3), (47, 50, 7)): o[(y >= a) & (y < b) & (np.abs(x - 31.5) < w), :3] = hexc("#d6a549")
    big = np.kron(o, np.ones((4, 4, 1))); [save_png(p / "pack_icon.png", big) for p in (RP, BP)]
def lang():
    L = [f"item.{NS}:{k}.name={v}" for k, v in ITEMS.items()] + [f"entity.{NS}:{k}.name={v}" for k, v in ENT.items()] + [f"item.spawn_egg.entity.{NS}:{k}.name=Spawn {v}" for k, v in ENT.items()] + [f"tile.{NS}:{k}.name={v}" for k, v in blocks.NAMES.items()] + [f"{k}={v}" for k, v in TEXT.items()]
    for p in (RP, BP): (p / "texts").mkdir(exist_ok=True); (p / "texts" / "en_US.lang").write_text("\n".join(L + ["pack.name=HOTHOUSE", "pack.description=An original superpowered New York."]) + "\n"); write_json(p / "texts" / "languages.json", ["en_US"])
def scripts():
    """Only files that main.js reaches are shipped; unfinished systems stay in tools/scripts."""
    src, dst = ROOT / "tools" / "scripts", BP / "scripts"; shutil.rmtree(dst, ignore_errors=True); todo, seen = [src / "main.js"], set()
    while todo:
        f = todo.pop().resolve()
        if f in seen: continue
        seen.add(f); t = f.read_text(); q = dst / f.relative_to(src); q.parent.mkdir(parents=True, exist_ok=True); q.write_text(t); todo += [f.parent / m for m in re.findall(r'from "(\.[^"]+)"', t)]
    return len(seen)
def archive():
    out = ROOT / "dist"; out.mkdir(exist_ok=True); f = out / "HOTHOUSE.mcaddon"
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p, n in ((BP, "HOTHOUSE_BP"), (RP, "HOTHOUSE_RP")):
            for q in sorted(p.rglob("*")):
                if q.is_file(): i = zipfile.ZipInfo(f"{n}/{q.relative_to(p)}", (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, q.read_bytes())
    return f.stat().st_size

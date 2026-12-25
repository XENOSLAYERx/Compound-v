#!/usr/bin/env python3
"""Builds both packs from source. `--fast` skips sounds and particles when they already exist."""
import sys, time; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hh import anims, blocks, cast, metro, core, entities, items, pack, particles, sounds
import shutil
fast = "--fast" in sys.argv and (core.RP / "sounds" / "sound_definitions.json").exists(); t = time.time()
for p, ds in ((core.RP, ["models", "animations", "animation_controllers", "entity", "attachables", "render_controllers", "textures/hh"]), (core.BP, ["entities", "blocks", "items", "loot_tables", "structures", "scripts"])):
    for d in ds: shutil.rmtree(p / d, ignore_errors=True)
def step(n, fn): r = fn(); print(f"{n:<12}{r}")
step("models", lambda: len([m.emit() for m in cast.ALL()])); step("animations", lambda: len(anims.emit()))
if not fast: step("particles", particles.emit); step("sounds", sounds.emit)
step("blocks", blocks.defs); step("items", items.defs); step("entities", entities.emit)
r, _ = metro.emit(); print("city        ", r)
if r["bad"]: sys.exit("City routes are blocked: " + str(r["bad"]))
pack.manifests(); pack.icon(); pack.lang(); step("scripts", pack.scripts); step("archive", lambda: f"{pack.archive() / 1024:.0f} KB in dist/HOTHOUSE.mcaddon"); print(f"done in {time.time() - t:.1f} s")

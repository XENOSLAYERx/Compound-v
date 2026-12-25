#!/usr/bin/env python3
"""Makes dist/HOTHOUSE.mcworld: a new world with the packs inside and New York already standing. Usage: world.py <Bedrock server dir>
The rest of the world is empty water; the add-on builds city after city on it as players travel."""
import json, shutil, subprocess, sys, zipfile; from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; SRV = Path(sys.argv[1]).resolve(); W = SRV / "worlds" / "hh_city"; A = json.dumps(dict(x=-286, y=-56, z=-268)).replace('"', '\\"')
r = subprocess.run([sys.executable, ROOT / "tools/bds.py", SRV, "--world", "hh_city", "--water", "--port", "19152", "--seconds", "240", "--until", "HH FOUNDED", "--cmd", f'scriptevent hh:found {json.dumps(dict(x=-286, y=-56, z=-268))}'], capture_output=True, text=True); print(r.stdout[-2500:])
if "HH FOUNDED" not in r.stdout: sys.exit("The city was not finished; no world written.")
sys.path.insert(0, str(ROOT / "tools")); from hh import nbt
d = W / "level.dat"; raw = d.read_bytes(); v = nbt.load(raw[8:]); v["LevelName"] = "HOTHOUSE"; v["SpawnX"], v["SpawnY"], v["SpawnZ"] = 0, -47, 0; v["Time"] = 1000; b = nbt.dump(v); d.write_bytes(raw[:4] + len(b).to_bytes(4, "little") + b); (W / "levelname.txt").write_text("HOTHOUSE")
icon = ROOT / "docs/previews/world_icon.jpeg"; icon.exists() and shutil.copy(icon, W / "world_icon.jpeg"); out = ROOT / "dist" / "HOTHOUSE.mcworld"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z: [z.write(p, p.relative_to(W)) for p in sorted(W.rglob("*")) if p.is_file() and p.name != "LOCK"]
print(f"{out.stat().st_size / 1e6:.1f} MB", out)

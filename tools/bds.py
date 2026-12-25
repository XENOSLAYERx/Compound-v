#!/usr/bin/env python3
"""Runs the packs on a Bedrock Dedicated Server. Usage: bds.py <server dir> [--test] [--seconds N] [--cmd "say hi"]
--test adds a small test pack that drives simulated players (needs the Beta APIs experiment, test world only)."""
import json, os, re, shutil, subprocess, sys, threading, time; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hh import nbt, core
SRV = Path(sys.argv[1]).resolve(); A = sys.argv[2:]; TEST = "--test" in A; opt = lambda k, d: A[A.index(k) + 1] if k in A else d; SECS = int(opt("--seconds", 25)); WORLD = opt("--world", "hh_test"); KEEP = "--keep" in A
W = SRV / "worlds" / WORLD
def props():
    p = SRV / "server.properties"; s = p.read_text(); port = opt("--port", "19132")
    for k, v in {"level-name": WORLD, "online-mode": "false", "allow-list": "false", "allow-cheats": "true", "content-log-file-enabled": "false", "content-log-console-output-enabled": "true", "server-port": port, "server-portv6": str(int(port) + 1), "enable-lan-visibility": "false", "tick-distance": "8", "gamemode": "creative", "difficulty": "normal"}.items(): s = re.sub(rf"(?m)^{k}=.*$", f"{k}={v}", s) if re.search(rf"(?m)^{k}=", s) else s + f"\n{k}={v}\n"
    p.write_text(s)
def run(secs, cmds=(), until=None):
    e = {**os.environ, "LD_LIBRARY_PATH": str(SRV)}; p = subprocess.Popen(["./bedrock_server"], cwd=SRV, env=e, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1); L = []; go = threading.Event(); end = threading.Event()
    def rd():
        for l in p.stdout:
            L.append(l.rstrip()); "Server started." in l and go.set(); until and until in l and end.set()
        go.set(); end.set()
    threading.Thread(target=rd, daemon=True).start(); go.wait(60)
    for c in cmds: p.stdin.write(c + "\n"); p.stdin.flush()
    end.wait(secs) if until else time.sleep(secs)
    try: p.stdin.write("stop\n"); p.stdin.flush(); p.wait(20)
    except Exception: p.kill()
    return L
def install():
    (W / "behavior_packs").mkdir(parents=True, exist_ok=True); (W / "resource_packs").mkdir(exist_ok=True); b, r = [], []
    for src, dst, lst in [(core.BP, "behavior_packs/hh", b), (core.RP, "resource_packs/hh", r)] + ([(core.ROOT / "tools/test_pack", "behavior_packs/hhtest", b)] if TEST else []):
        shutil.rmtree(W / dst, ignore_errors=True); shutil.copytree(src, W / dst); h = json.loads((src / "manifest.json").read_text())["header"]; lst.append({"pack_id": h["uuid"], "version": h["version"]})
    (W / "world_behavior_packs.json").write_text(json.dumps(b)); (W / "world_resource_packs.json").write_text(json.dumps(r))
def fresh():
    shutil.rmtree(W, ignore_errors=True); run(1); d = W / "level.dat"; raw = d.read_bytes(); v = nbt.load(raw[8:]); shutil.rmtree(W / "db"); v["Generator"] = 2; v["commandsEnabled"] = nbt.Byte(1)
    v["experiments"] = {**{k: x for k, x in v.get("experiments", {}).items()}, **({"gametest": nbt.Byte(1), "experiments_ever_used": nbt.Byte(1), "saved_with_toggled_experiments": nbt.Byte(1)} if TEST else {})}
    v["SpawnX"], v["SpawnY"], v["SpawnZ"] = 0, -60, 0
    b = nbt.dump(v); d.write_bytes(raw[:4] + len(b).to_bytes(4, "little") + b)
props()
if not (KEEP and W.exists()): fresh()
install(); lines = run(SECS, [A[i + 1] for i, a in enumerate(A) if a == "--cmd"], opt("--until", "HHTEST DONE" if TEST else None))
skip = re.compile(r"NO LOG FILE|Version:|Session ID|Build ID|Branch|Commit ID|Configuration|Level Name|Game mode|Difficulty|IPv|Pack Stack|opening worlds|Telemetry|^=+|^\s*$|port", re.I)
out = [l for l in lines if not skip.search(l)] if "--all" not in A else lines
print("\n".join(out)); (SRV / "last.log").write_text("\n".join(lines)); bad = [l for l in lines if re.search(r"ERROR|HHTEST FAIL", l)]
print(f"\n{len(bad)} error lines"); sys.exit(1 if bad else 0)

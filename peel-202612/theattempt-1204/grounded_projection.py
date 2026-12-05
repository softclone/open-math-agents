#!/usr/bin/env python3
"""grounded_projection.py — n=12 wall projection anchored to the LIVE run faces.

ref wall = mean(live chunk_s) x 11685 chunks / 6 workers  (parsed from run.log).
opt wall = measured opt CPU/parent (canonical_opt + expand2) x 4000 x 11685 / 6,
on a region-stratified sample of the sorted level-11 bin (early/sparse .. late/
dense) so the fanout and search-space mix match the live chunk distribution.
GP841, single core, bounded.  -> grounded_projection_results.json"""
import sys, time, math, struct, json, re, statistics
from collections import Counter
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import census_n8_lib as L, peel_memo as PM, opt_core as O, final_core as F
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))
DATA = Path("C:/Users/user/shop4/data")
OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
R = {}
N_CHUNKS = 11685; PER_CHUNK = 4000; WORKERS = 6

# ---- parse live chunk_s faces ---------------------------------------------
log = (DATA/"peel-n12-run.log").read_text(errors="ignore")
cs = [float(m) for m in re.findall(r"chunk_s=([0-9.]+)", log)]
raws = [int(m) for m in re.findall(r"raw=(\d+)", log)]
R["live_chunks_logged"] = len(cs)
R["live_chunk_s_mean"] = round(statistics.mean(cs), 2)
R["live_chunk_s_median"] = round(statistics.median(cs), 2)
R["live_chunk_s_min"] = min(cs); R["live_chunk_s_max"] = max(cs)
R["live_raw_per_chunk_mean"] = round(statistics.mean(raws), 1)
R["live_raw_per_parent"] = round(statistics.mean(raws)/PER_CHUNK, 2)
ref_wall_h = statistics.mean(cs) * N_CHUNKS / WORKERS / 3600
R["proj_ref_wall_hours"] = round(ref_wall_h, 2)
R["proj_ref_wall_days"] = round(ref_wall_h/24, 2)

# ---- stratified opt sample -------------------------------------------------
fmt11 = struct.Struct("<11H")
binp = DATA/"peel-n11-level11-sorted.bin"
cnt = binp.stat().st_size // fmt11.size
R["level11_keys"] = cnt
# 12 regions spread across the bin, 40 contiguous parents each (chunk-like)
regions = 12; per_reg = 40
opt_canon_t = 0.0; opt_expand_t = 0.0; nchild = 0; nparent = 0
START = 4000  # live gen12 chunks start >= 4000; skip the extreme sparse head
span = cnt - START
with open(binp, "rb") as f:
    for r in range(regions):
        base = START + (span // regions) * r
        f.seek(base * fmt11.size)
        blob = f.read(fmt11.size * per_reg)
        for rep in fmt11.iter_unpack(blob):
            t0 = time.perf_counter(); kids = list(O.expand2(rep, 11))
            opt_expand_t += time.perf_counter()-t0
            for c in kids:
                t0 = time.perf_counter(); F.canonical_opt(c, 12)
                opt_canon_t += time.perf_counter()-t0
                nchild += 1
            nparent += 1
R["opt_sample_parents"] = nparent
R["opt_sample_children"] = nchild
R["opt_children_per_parent"] = round(nchild/nparent, 2)
R["opt_canon_us_per_child"] = round(opt_canon_t/nchild*1e6, 3)
opt_per_parent = (opt_canon_t + opt_expand_t)/nparent
R["opt_cpu_us_per_parent"] = round(opt_per_parent*1e6, 2)
opt_chunk_s = opt_per_parent * PER_CHUNK
R["proj_opt_chunk_s_mean"] = round(opt_chunk_s, 3)
opt_wall_h = opt_chunk_s * N_CHUNKS / WORKERS / 3600
R["proj_opt_wall_hours"] = round(opt_wall_h, 3)
R["proj_opt_wall_minutes"] = round(opt_wall_h*60, 2)
R["proj_wall_speedup"] = round(ref_wall_h/opt_wall_h, 2)
R["proj_chunk_speedup"] = round(statistics.mean(cs)/opt_chunk_s, 2)
print(f"[live] {len(cs)} chunks logged: mean {statistics.mean(cs):.1f}s "
      f"(median {statistics.median(cs):.1f}, range {min(cs):.0f}-{max(cs):.0f}); "
      f"raw/parent {statistics.mean(raws)/PER_CHUNK:.1f}", flush=True)
print(f"[live] ref wall ~{ref_wall_h:.1f}h ({ref_wall_h/24:.2f} days) at {WORKERS} workers",
      flush=True)
print(f"[opt] {nparent} parents {nchild} children ({nchild/nparent:.1f}/parent); "
      f"canon {opt_canon_t/nchild*1e6:.2f}us/child; CPU/parent {opt_per_parent*1e6:.0f}us",
      flush=True)
print(f"[proj] opt chunk ~{opt_chunk_s:.2f}s -> opt wall ~{opt_wall_h:.2f}h "
      f"({opt_wall_h*60:.1f}min) at {WORKERS} workers; WALL SPEEDUP x{ref_wall_h/opt_wall_h:.1f}",
      flush=True)
R["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")
json.dump(R, open(OUT/"grounded_projection_results.json","w"), indent=1)
print(f"saved -> {OUT/'grounded_projection_results.json'}", flush=True)

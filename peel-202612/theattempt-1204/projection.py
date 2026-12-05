#!/usr/bin/env python3
"""projection.py — combined projection to n=12 wall time at 6 workers.

Grounded in measurement (GP841):
  * calibrate reference canonical cost-per-leaf on tractable n=12 children;
  * measure canonical_opt + expand2 CPU time per level-11 parent on a broad
    seek-sample, and sum reference search-space (leaves) per parent;
  * reference CPU/parent ESTIMATED = leaves/parent x cost-per-leaf (the reference
    cannot finish the bomb children, so this is the only honest estimate);
  * scale to 46,749,427 level-11 parents, divide by 6 workers -> wall projection.
Single core, bounded (<120s).  Results -> projection_results.json."""
import sys, time, math, struct, json, statistics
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
N_PARENTS = 46_749_427
WORKERS = 6

def ref_leaves(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    return math.prod(math.factorial(v) for v in Counter(dinv).values())

fmt11 = struct.Struct("<11H")
binp = DATA/"peel-n11-level11-sorted.bin"
cnt = binp.stat().st_size // fmt11.size
R["level11_keys"] = cnt
step = max(1, cnt//300)
parents = []
with open(binp,"rb") as f:
    for j in range(0, cnt, step):
        f.seek(j*fmt11.size); b = f.read(fmt11.size)
        if len(b) < fmt11.size: break
        parents.append(fmt11.unpack(b))

# ---- calibrate ref cost-per-leaf on tractable children --------------------
cal_t = 0.0; cal_leaves = 0; cal_n = 0
for rep in parents:
    for c in L.expand_children(rep, 11):
        rl = ref_leaves(c, 12)
        if 200 <= rl <= 150000:
            t0 = time.perf_counter(); PM.canonical(c, 12); dt = time.perf_counter()-t0
            cal_t += dt; cal_leaves += rl; cal_n += 1
        if cal_n >= 40: break
    if cal_n >= 40: break
cost_per_leaf = cal_t / cal_leaves
R["calibration_children"] = cal_n
R["calibration_ref_cost_per_leaf_us"] = round(cost_per_leaf*1e6, 5)

# ---- measure opt CPU/parent + ref leaves/parent on broad sample -----------
opt_canon_t = 0.0; opt_expand_t = 0.0; sum_leaves = 0; nchild = 0; nparent = 0
CAP = 45000
for rep in parents:
    t0 = time.perf_counter()
    kids = list(O.expand2(rep, 11))
    opt_expand_t += time.perf_counter()-t0
    for c in kids:
        sum_leaves += ref_leaves(c, 12)
        t0 = time.perf_counter(); F.canonical_opt(c, 12); opt_canon_t += time.perf_counter()-t0
        nchild += 1
    nparent += 1
    if nchild >= CAP: break
R["sample_parents"] = nparent
R["sample_children"] = nchild
R["children_per_parent"] = round(nchild/nparent, 2)
R["opt_canon_us_per_child"] = round(opt_canon_t/nchild*1e6, 3)
R["opt_expand_us_per_parent"] = round(opt_expand_t/nparent*1e6, 2)
R["ref_leaves_per_parent"] = round(sum_leaves/nparent, 1)
ref_canon_per_parent = (sum_leaves/nparent) * cost_per_leaf
opt_canon_per_parent = opt_canon_t/nparent
R["ref_canon_est_us_per_parent"] = round(ref_canon_per_parent*1e6, 1)
R["opt_canon_us_per_parent"] = round(opt_canon_per_parent*1e6, 1)
R["canonical_speedup_weighted"] = round(ref_canon_per_parent/opt_canon_per_parent, 2)

# ---- scale to full n=12 generation, 6 workers -----------------------------
# canonical-dominated wall (expand + set overhead added separately)
ref_canon_wall_h = ref_canon_per_parent * N_PARENTS / WORKERS / 3600
opt_canon_wall_h = opt_canon_per_parent * N_PARENTS / WORKERS / 3600
opt_expand_wall_h = (opt_expand_t/nparent) * N_PARENTS / WORKERS / 3600
R["proj_ref_canon_wall_hours"] = round(ref_canon_wall_h, 2)
R["proj_opt_canon_wall_hours"] = round(opt_canon_wall_h, 3)
R["proj_opt_expand_wall_hours"] = round(opt_expand_wall_h, 3)
R["proj_opt_canon_plus_expand_wall_hours"] = round(opt_canon_wall_h+opt_expand_wall_h, 3)
R["proj_canonical_wall_speedup"] = round(ref_canon_wall_h/opt_canon_wall_h, 2)
# live-face cross-check: 151-853 s per 4000-parent chunk at 6 workers
R["live_face_ref_s_per_4000_chunk_low"] = 151
R["live_face_ref_s_per_4000_chunk_high"] = 853
ref_s_per_parent_live_low = 151/4000*WORKERS   # CPU s/parent implied by live face
ref_s_per_parent_live_high = 853/4000*WORKERS
R["live_implied_ref_cpu_us_per_parent_low"] = round(ref_s_per_parent_live_low*1e6,1)
R["live_implied_ref_cpu_us_per_parent_high"] = round(ref_s_per_parent_live_high*1e6,1)
print(f"[cal] ref cost/leaf={cost_per_leaf*1e6:.5f}us over {cal_n} children", flush=True)
print(f"[sample] {nparent} parents, {nchild} children ({nchild/nparent:.1f}/parent)", flush=True)
print(f"[sample] opt canon {opt_canon_t/nchild*1e6:.2f}us/child; ref leaves/parent "
      f"{sum_leaves/nparent:.0f}", flush=True)
print(f"[speedup] canonical weighted x{ref_canon_per_parent/opt_canon_per_parent:.1f}", flush=True)
print(f"[proj] ref canon wall ~{ref_canon_wall_h:.1f}h -> opt canon wall "
      f"~{opt_canon_wall_h:.2f}h (+expand {opt_expand_wall_h:.2f}h) at {WORKERS} workers",
      flush=True)
R["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")
json.dump(R, open(OUT/"projection_results.json","w"), indent=1)
print(f"saved -> {OUT/'projection_results.json'}", flush=True)

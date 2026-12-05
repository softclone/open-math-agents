#!/usr/bin/env python3
"""n12_face.py — deployment-relevant speedup at n=12 (the live 151-853s chunks).

canonical() work ~ number of invariant-block-respecting relabeling leaves =
prod(block factorials).  True-twin pruning collapses each twin class of size s
from s! to 1.  The sparse-region chunks (853s) are dominated by antichain-like
blocks whose elements are ALL true twins -> collapse entirely.  We measure the
leaf-count reduction sum(ref_leaves)/sum(twin_leaves) over real level-11->12
children = the projected canonical speedup for those chunks, plus canonical2
wall time.  Reference timing is bounded to tractable children only.
GP841, single core, seek-sampling (no full-bin load)."""
import sys, time, math, struct, statistics, json
from collections import Counter
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import census_n8_lib as L, peel_memo as PM, opt_core as O
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))
DATA = Path("C:/Users/user/shop4/data")
OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
R = {}

def ref_leaves(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    return math.prod(math.factorial(v) for v in Counter(dinv).values())

def twin_leaves(down, n):
    up = O._up_masks(down, n)
    key = [((O.POPC[down[i]], O.POPC[up[i]]), down[i], up[i]) for i in range(n)]
    return math.prod(math.factorial(v) for v in Counter(key).values())

fmt11 = struct.Struct("<11H")
binp = DATA / "peel-n11-level11-sorted.bin"
fsz = binp.stat().st_size
cnt = fsz // fmt11.size
R["level11_keys"] = cnt
# seek-sample 250 parents spread across the sorted bin
step = max(1, cnt // 250)
parents = []
with open(binp, "rb") as f:
    for j in range(0, cnt, step):
        f.seek(j * fmt11.size)
        b = f.read(fmt11.size)
        if len(b) < fmt11.size:
            break
        parents.append(fmt11.unpack(b))
R["parents_sampled"] = len(parents)

sum_ref = sum_twin = 0
nchild = 0
timed_opt = 0
ratios = []
t_opt = 0.0
ref_calls = 0; t_ref = 0.0
big_count = 0           # children with ref_leaves >= 1e6 (factorial bomb)
big_ref_leaves = 0
CAP = 6000
for rep in parents:
    for c in L.expand_children(rep, 11):
        rl = ref_leaves(c, 12)
        tl = twin_leaves(c, 12)
        sum_ref += rl; sum_twin += tl
        ratios.append(rl / tl)
        if rl >= 1_000_000:
            big_count += 1; big_ref_leaves += rl
        t0 = time.perf_counter()
        if tl <= 200000:
            O.canonical2(c, 12)
            t_opt += time.perf_counter() - t0
            timed_opt += 1
        nchild += 1
        if ref_calls < 25 and t_ref < 25.0 and rl <= 300000:
            t0 = time.perf_counter()
            PM.canonical(c, 12)
            dt = time.perf_counter() - t0
            t_ref += dt; ref_calls += 1
            if dt > 8.0:
                ref_calls = 25
        if nchild >= CAP:
            break
    if nchild >= CAP:
        break

R["n12_children"] = nchild
R["sum_ref_leaves"] = sum_ref
R["sum_twin_leaves"] = sum_twin
R["leaf_reduction_weighted"] = round(sum_ref / sum_twin, 3)
R["leaf_reduction_median"] = round(statistics.median(ratios), 3)
R["leaf_reduction_mean"] = round(statistics.mean(ratios), 3)
R["frac_children_reduction_ge10"] = round(sum(r >= 10 for r in ratios) / nchild, 4)
R["factorial_bomb_children_ge1e6"] = big_count
R["factorial_bomb_ref_leaves"] = big_ref_leaves
R["canonical2_opt_us_per_call"] = round(t_opt / max(1, timed_opt) * 1e6, 3)
R["canonical2_opt_total_s"] = round(t_opt, 4)
R["canonical2_opt_calls_timed"] = timed_opt
R["ref_calls_timed"] = ref_calls
R["ref_us_per_call_tractable"] = round(t_ref / max(1, ref_calls) * 1e6, 3)
print(f"[n12] {nchild} children from {len(parents)} level-11 parents", flush=True)
print(f"[n12] leaf reduction WEIGHTED sum(ref)/sum(twin) = x{sum_ref/sum_twin:.2f}", flush=True)
print(f"[n12] leaf reduction median=x{statistics.median(ratios):.2f} "
      f"mean=x{statistics.mean(ratios):.2f}; frac>=10x={sum(r>=10 for r in ratios)/nchild:.3f}",
      flush=True)
print(f"[n12] factorial-bomb children (ref>=1e6 leaves): {big_count} "
      f"({big_ref_leaves} ref leaves)", flush=True)
print(f"[n12] canonical2 {t_opt/max(1,timed_opt)*1e6:.2f}us/call ({t_opt:.3f}s, "
      f"{timed_opt} timed); ref tractable {t_ref/max(1,ref_calls)*1e6:.2f}us/call "
      f"({ref_calls} calls)", flush=True)
R["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")
json.dump(R, open(OUT/"n12_face_results.json","w"), indent=1)
print(f"saved -> {OUT/'n12_face_results.json'}", flush=True)

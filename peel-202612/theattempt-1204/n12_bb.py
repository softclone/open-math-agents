#!/usr/bin/env python3
"""n12_bb.py — does incremental B&B (canonical3) crack the n=12 big-NON-twin-block
factorial bomb that twin-pruning cannot?  Measure on real level-11->12 children
with large-but-tractable ref search space, verify equality, and time canonical3
on the bomb children the reference cannot finish.  GP841, single core, bounded."""
import sys, time, math, struct, statistics, json
from collections import Counter
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import census_n8_lib as L, peel_memo as PM, opt_core as O, bb_core as BB
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))
DATA = Path("C:/Users/user/shop4/data")
OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
R = {}

def ref_leaves(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    return math.prod(math.factorial(v) for v in Counter(dinv).values())

fmt11 = struct.Struct("<11H")
binp = DATA / "peel-n11-level11-sorted.bin"
cnt = binp.stat().st_size // fmt11.size
step = max(1, cnt // 250)
parents = []
with open(binp, "rb") as f:
    for j in range(0, cnt, step):
        f.seek(j * fmt11.size)
        b = f.read(fmt11.size)
        if len(b) < fmt11.size:
            break
        parents.append(fmt11.unpack(b))

# bucket children by ref search space
mid = []      # 1000 <= rl <= 200000 : ref slow but finishes -> paired speedup
bomb = []     # rl >= 1e6 : ref intractable -> canonical3 wall time only
for rep in parents:
    for c in L.expand_children(rep, 11):
        rl = ref_leaves(c, 12)
        if 1000 <= rl <= 200000:
            mid.append((c, rl))
        elif rl >= 1_000_000:
            bomb.append((c, rl))
    if len(mid) >= 400 and len(bomb) >= 60:
        break
mid = mid[:150]; bomb = bomb[:8]
R["mid_children"] = len(mid); R["bomb_children"] = len(bomb)

# equality + paired timing on mid (time ref once, reuse for equality)
mism = 0; t_ref = 0.0; t_bb = 0.0; t_c2 = 0.0
for c, rl in mid:
    t0 = time.perf_counter(); a = PM.canonical(c, 12); t_ref += time.perf_counter()-t0
    t0 = time.perf_counter(); b = BB.canonical3(c, 12); t_bb += time.perf_counter()-t0
    t0 = time.perf_counter(); O.canonical2(c, 12); t_c2 += time.perf_counter()-t0
    if a != b:
        mism += 1
R["mid_equality_mismatches"] = mism
R["mid_ref_us"] = round(t_ref/len(mid)*1e6, 2)
R["mid_bb_us"] = round(t_bb/len(mid)*1e6, 2)
R["mid_c2_us"] = round(t_c2/len(mid)*1e6, 2)
R["mid_bb_speedup"] = round(t_ref/t_bb, 3)
R["mid_c2_speedup"] = round(t_ref/t_c2, 3)
print(f"[mid {len(mid)}] equality mism={mism}; ref {t_ref/len(mid)*1e6:.1f}us | "
      f"BB {t_bb/len(mid)*1e6:.1f}us (x{t_ref/t_bb:.2f}) | c2 {t_c2/len(mid)*1e6:.1f}us "
      f"(x{t_ref/t_c2:.2f})", flush=True)

# canonical3 on bomb children (ref intractable).  Guard: skip if it would explode.
t_bb_bomb = 0.0; done = 0; bomb_eq = 0
for c, rl in bomb:
    t0 = time.perf_counter()
    key = BB.canonical3(c, 12)
    dt = time.perf_counter() - t0
    t_bb_bomb += dt; done += 1
    if dt > 5.0:
        print(f"  [bomb] canonical3 took {dt:.2f}s on rl={rl} -- stopping bomb timing",
              flush=True)
        break
R["bomb_bb_calls"] = done
R["bomb_bb_us"] = round(t_bb_bomb/max(1,done)*1e6, 2)
R["bomb_bb_total_s"] = round(t_bb_bomb, 4)
R["bomb_ref_leaves_median"] = int(statistics.median([rl for _, rl in bomb]))
print(f"[bomb {done}] canonical3 {t_bb_bomb/max(1,done)*1e6:.1f}us/call "
      f"({t_bb_bomb:.3f}s); ref leaves median={R['bomb_ref_leaves_median']} "
      f"(ref intractable)", flush=True)
R["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")
json.dump(R, open(OUT/"n12_bb_results.json","w"), indent=1)
print(f"saved -> {OUT/'n12_bb_results.json'}", flush=True)

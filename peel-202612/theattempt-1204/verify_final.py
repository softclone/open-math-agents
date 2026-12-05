#!/usr/bin/env python3
"""verify_final.py — GP841 correctness + speedup faces for canonical_opt (hybrid
twin-pruning + B&B) and expand2 vs the live reference.  >=100k real-child equality
gate.  Single core, bounded.  Results -> verify_final_results.json."""
import sys, pickle, json, time, random, math, struct, statistics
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
rng = random.Random(841)

# ---- V1: >=100k n=9 equality + expand2 set equality -----------------------
reps = list(pickle.load(open(DATA/"peel-n10-level8.pkl","rb")).values())
R["level8_parents"] = len(reps)
idx = list(range(len(reps))); rng.shuffle(idx)
children = []; pu = []
for i in idx:
    children.extend(L.expand_children(reps[i], 8)); pu.append(i)
    if len(children) >= 110000:
        break
R["V1_children"] = len(children)
mism = 0
for c in children:
    if F.canonical_opt(c, 9) != PM.canonical(c, 9):
        mism += 1
R["V1_canonical_mismatches"] = mism
ex_mism = 0
for i in pu[:300]:
    if set(L.expand_children(reps[i], 8)) != set(O.expand2(reps[i], 8)):
        ex_mism += 1
R["V1_expand_mismatches"] = ex_mism
R["V1_pass"] = (mism == 0 and ex_mism == 0)
print(f"[V1] canonical_opt==canonical on {len(children)} n=9 children: mism={mism}; "
      f"expand2 set-equal 300 parents: mism={ex_mism}", flush=True)
assert mism == 0 and ex_mism == 0

# ---- V2: n=9 paired speedup ----------------------------------------------
t0 = time.perf_counter()
for c in children: PM.canonical(c, 9)
tr = time.perf_counter() - t0
t0 = time.perf_counter()
for c in children: F.canonical_opt(c, 9)
to = time.perf_counter() - t0
R["V2_n9_ref_us"] = round(tr/len(children)*1e6, 3)
R["V2_n9_opt_us"] = round(to/len(children)*1e6, 3)
R["V2_n9_speedup"] = round(tr/to, 3)
print(f"[V2] n=9 ref {tr/len(children)*1e6:.2f}us opt {to/len(children)*1e6:.2f}us "
      f"-> x{tr/to:.2f}", flush=True)

# ---- V3: n=12 large-block equality + speedup ------------------------------
def ref_leaves(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    return math.prod(math.factorial(v) for v in Counter(dinv).values())
fmt11 = struct.Struct("<11H")
binp = DATA/"peel-n11-level11-sorted.bin"
cnt = binp.stat().st_size // fmt11.size
step = max(1, cnt//250)
parents = []
with open(binp,"rb") as f:
    for j in range(0, cnt, step):
        f.seek(j*fmt11.size); b = f.read(fmt11.size)
        if len(b) < fmt11.size: break
        parents.append(fmt11.unpack(b))
mid = []; bomb = []
for rep in parents:
    for c in L.expand_children(rep, 11):
        rl = ref_leaves(c, 12)
        if 1000 <= rl <= 200000: mid.append((c, rl))
        elif rl >= 1_000_000: bomb.append((c, rl))
    if len(mid) >= 300 and len(bomb) >= 40: break
mid = mid[:100]; bomb = bomb[:10]
mism12 = 0; tr12 = 0.0; to12 = 0.0
for c, rl in mid:
    t0 = time.perf_counter(); a = PM.canonical(c, 12); tr12 += time.perf_counter()-t0
    t0 = time.perf_counter(); b = F.canonical_opt(c, 12); to12 += time.perf_counter()-t0
    if a != b: mism12 += 1
R["V3_mid_children"] = len(mid)
R["V3_mid_mismatches"] = mism12
R["V3_mid_ref_us"] = round(tr12/len(mid)*1e6, 2)
R["V3_mid_opt_us"] = round(to12/len(mid)*1e6, 2)
R["V3_mid_speedup"] = round(tr12/to12, 2)
# bomb: canonical_opt wall time (ref intractable); equality on first few via
# cross-check canonical_opt vs canonical3 (both optimized) is not a ref check,
# so verify bomb equality against ref ONLY where ref finishes quickly is unsafe;
# instead we rely on V1 (110k) + mid (100) ref-equality for correctness.
tb = 0.0; bd = 0
for c, rl in bomb:
    t0 = time.perf_counter(); F.canonical_opt(c, 12); dt = time.perf_counter()-t0
    tb += dt; bd += 1
    if dt > 5.0: break
R["V3_bomb_calls"] = bd
R["V3_bomb_opt_us"] = round(tb/max(1,bd)*1e6, 2)
R["V3_bomb_ref_leaves_median"] = int(statistics.median([rl for _,rl in bomb]))
print(f"[V3] n=12 mid {len(mid)}: mism={mism12} ref {tr12/len(mid)*1e6:.0f}us opt "
      f"{to12/len(mid)*1e6:.1f}us -> x{tr12/to12:.0f}; bomb {bd}: opt "
      f"{tb/max(1,bd)*1e6:.1f}us (ref leaves median {R['V3_bomb_ref_leaves_median']}, "
      f"intractable)", flush=True)
assert mism12 == 0

R["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")
json.dump(R, open(OUT/"verify_final_results.json","w"), indent=1)
print(f"saved -> {OUT/'verify_final_results.json'}", flush=True)
print("ALL EQUALITY GATES PASS" if R["V1_pass"] and mism12==0 else "FAILURE", flush=True)

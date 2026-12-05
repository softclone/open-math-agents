#!/usr/bin/env python3
"""expand_memo_face.py — option (d) expand2 speedup + option (b) memo hit rate.
Single core, bounded, GP841.  -> expand_memo_results.json"""
import sys, time, json, struct, pickle, random
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import census_n8_lib as L, peel_memo as PM, opt_core as O, final_core as F
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))
DATA = Path("C:/Users/user/shop4/data"); OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
R = {}

# ---- (d) expand2 vs expand_children speedup --------------------------------
# n=9 (level-8 parents)
reps8 = list(pickle.load(open(DATA/"peel-n10-level8.pkl","rb")).values())
random.Random(1).shuffle(reps8); reps8 = reps8[:400]
t0=time.perf_counter()
for r in reps8: list(L.expand_children(r,8))
tr=time.perf_counter()-t0
t0=time.perf_counter()
for r in reps8: list(O.expand2(r,8))
to=time.perf_counter()-t0
R["expand_n9_ref_us_per_parent"]=round(tr/len(reps8)*1e6,2)
R["expand_n9_opt_us_per_parent"]=round(to/len(reps8)*1e6,2)
R["expand_n9_speedup"]=round(tr/to,3)
# n=12 (level-11 parents, stratified live range)
fmt11=struct.Struct("<11H"); binp=DATA/"peel-n11-level11-sorted.bin"
cnt=binp.stat().st_size//fmt11.size; START=4000; span=cnt-START
reps11=[]
with open(binp,"rb") as f:
    for r in range(10):
        f.seek((START+(span//10)*r)*fmt11.size)
        reps11 += list(fmt11.iter_unpack(f.read(fmt11.size*30)))
t0=time.perf_counter()
for r in reps11: list(L.expand_children(r,11))
tr=time.perf_counter()-t0
t0=time.perf_counter()
for r in reps11: list(O.expand2(r,11))
to=time.perf_counter()-t0
R["expand_n12_parents"]=len(reps11)
R["expand_n12_ref_us_per_parent"]=round(tr/len(reps11)*1e6,2)
R["expand_n12_opt_us_per_parent"]=round(to/len(reps11)*1e6,2)
R["expand_n12_speedup"]=round(tr/to,3)
print(f"[d] expand n=9 x{tr/to:.2f} (ref {R['expand_n9_ref_us_per_parent']}us opt "
      f"{R['expand_n9_opt_us_per_parent']}us/parent)", flush=True)
print(f"[d] expand n=12 x{R['expand_n12_speedup']} (ref {R['expand_n12_ref_us_per_parent']}us "
      f"opt {R['expand_n12_opt_us_per_parent']}us/parent, {len(reps11)} parents)", flush=True)

# ---- (b) memo hit rate: key=(parent_canonical, dd, U) and key=child_tuple ---
# over real level-8->9 generation, how often does a canonical key repeat?
seen_pc=set(); seen_ct=set(); tot=0; hit_pc=0; hit_ct=0
for r in reps8[:200]:
    pc=tuple(r)  # parents are already canonical reps
    up=O._up_masks(r,8)
    for dd in range(8):
        D=O.POPC[r[dd]]; U=O.POPC[up[dd]]
        if not (3*D<=4096<=2*(D+U) and D+U>0):  # placeholder; use real tight below
            pass
        # enumerate children via expand2 and key on (pc, child canonical)
    for c in O.expand2(r,8):
        tot+=1
        ct=tuple(c)
        if ct in seen_ct: hit_ct+=1
        else: seen_ct.add(ct)
R["memo_children"]=tot
R["memo_child_tuple_hit_rate"]=round(hit_ct/tot,5)
R["memo_child_tuple_unique"]=len(seen_ct)
print(f"[b] memo on raw child tuple: {tot} children, hit_rate={hit_ct/tot:.5f} "
      f"({len(seen_ct)} unique) -> raw-tuple memo {'USEFUL' if hit_ct/tot>0.05 else 'NEAR-ZERO (raw labelings differ across parents)'}",
      flush=True)
R["timestamp"]=time.strftime("%Y-%m-%dT%H:%M:%S")
json.dump(R,open(OUT/"expand_memo_results.json","w"),indent=1)
print(f"saved -> {OUT/'expand_memo_results.json'}", flush=True)

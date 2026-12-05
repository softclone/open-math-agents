#!/usr/bin/env python3
"""c_verify.py — verify canon.dll (C interop) == reference, measure C speedup.
Single core, bounded, GP841.  -> c_verify_results.json"""
import sys, time, json, struct, pickle, random, math
from collections import Counter
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/c_interop")
import census_n8_lib as L, peel_memo as PM, opt_core as O, c_interop as C
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))
DATA = Path("C:/Users/user/shop4/data"); OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
R = {}

# ---- n=9 equality + speedup ------------------------------------------------
reps = list(pickle.load(open(DATA/"peel-n10-level8.pkl","rb")).values())
random.Random(3).shuffle(reps)
children = []
for r in reps:
    children.extend(L.expand_children(r, 8))
    if len(children) >= 110000: break
children = children[:110000]
ref = [PM.canonical(c, 9) for c in children]
t0=time.perf_counter(); cref=[PM.canonical(c,9) for c in children]; tr=time.perf_counter()-t0
t0=time.perf_counter(); cout=C.canonical_batch(children,9); tc=time.perf_counter()-t0
t0=time.perf_counter(); pout=[O.canonical_opt(c,9) for c in children]; tp=time.perf_counter()-t0
mism=sum(1 for a,b in zip(ref,cout) if a!=b)
R["n9_children"]=len(children); R["n9_c_mismatches"]=mism
R["n9_ref_us"]=round(tr/len(children)*1e6,3)
R["n9_c_us"]=round(tc/len(children)*1e6,3)
R["n9_pyopt_us"]=round(tp/len(children)*1e6,3)
R["n9_c_speedup_vs_ref"]=round(tr/tc,2)
R["n9_c_speedup_vs_pyopt"]=round(tp/tc,2)
print(f"[n=9] {len(children)} children C mism={mism}; ref {tr/len(children)*1e6:.2f}us "
      f"C {tc/len(children)*1e6:.2f}us pyopt {tp/len(children)*1e6:.2f}us -> "
      f"C x{tr/tc:.1f} vs ref, x{tp/tc:.1f} vs pyopt", flush=True)
assert mism==0

# ---- n=12 mid equality + speedup, bomb timing ------------------------------
def ref_leaves(down,n):
    up=O._up_masks(down,n); dinv=[(O.POPC[down[i]],O.POPC[up[i]]) for i in range(n)]
    return math.prod(math.factorial(v) for v in Counter(dinv).values())
fmt11=struct.Struct("<11H"); binp=DATA/"peel-n11-level11-sorted.bin"
cnt=binp.stat().st_size//fmt11.size; START=4000; span=cnt-START
mid=[]; bomb=[]
with open(binp,"rb") as f:
    for r in range(12):
        f.seek((START+(span//12)*r)*fmt11.size)
        for rep in fmt11.iter_unpack(f.read(fmt11.size*40)):
            for c in L.expand_children(rep,11):
                rl=ref_leaves(c,12)
                if 1000<=rl<=200000: mid.append(c)
                elif rl>=1_000_000: bomb.append(c)
        if len(mid)>=300 and len(bomb)>=40: break
mid=mid[:100]; bomb=bomb[:20]
t0=time.perf_counter(); mref=[PM.canonical(c,12) for c in mid]; mtr=time.perf_counter()-t0
t0=time.perf_counter(); mcout=C.canonical_batch(mid,12); mtc=time.perf_counter()-t0
t0=time.perf_counter(); mpout=[O.canonical_opt(c,12) for c in mid]; mtp=time.perf_counter()-t0
mm=sum(1 for a,b in zip(mref,mcout) if a!=b)
R["n12_mid_children"]=len(mid); R["n12_mid_c_mismatches"]=mm
R["n12_mid_ref_us"]=round(mtr/len(mid)*1e6,2)
R["n12_mid_c_us"]=round(mtc/len(mid)*1e6,3)
R["n12_mid_pyopt_us"]=round(mtp/len(mid)*1e6,3)
R["n12_mid_c_speedup_vs_ref"]=round(mtr/mtc,2)
R["n12_mid_c_speedup_vs_pyopt"]=round(mtp/mtc,2)
t0=time.perf_counter(); bcout=C.canonical_batch(bomb,12); btc=time.perf_counter()-t0
R["n12_bomb_children"]=len(bomb)
R["n12_bomb_c_us"]=round(btc/len(bomb)*1e6,3) if bomb else None
print(f"[n=12 mid] {len(mid)} C mism={mm}; ref {mtr/len(mid)*1e6:.0f}us C "
      f"{mtc/len(mid)*1e6:.2f}us pyopt {mtp/len(mid)*1e6:.1f}us -> C x{mtr/mtc:.0f} vs ref, "
      f"x{mtp/mtc:.1f} vs pyopt", flush=True)
print(f"[n=12 bomb] {len(bomb)} C {(btc/len(bomb)*1e6) if bomb else 0:.2f}us/child (ref intractable)", flush=True)
assert mm==0
R["timestamp"]=time.strftime("%Y-%m-%dT%H:%M:%S")
json.dump(R,open(OUT/"c_verify_results.json","w"),indent=1)
print(f"saved -> {OUT/'c_verify_results.json'}", flush=True)
print("C INTEROP EQUALITY PASS" if mism==0 and mm==0 else "FAILURE", flush=True)

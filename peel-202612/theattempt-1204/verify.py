#!/usr/bin/env python3
"""verify.py — GP841 verification + speedup faces for opt_core vs the snapshotted
reference (peel_memo.canonical / census_n8_lib.expand_children).

Faces:
  V1 equality: canonical2(child)==canonical(child) on >=100k REAL level-8->9
     children; expand2 set-equal to expand_children on 300 real parents.
  V2 canonical speedup: paired timing over the same children (ref vs opt).
  V3 expand speedup: full level-8->9 generation, all 16,999 parents (ref vs opt).
  V4 memo (b) hit rates on real level-8->9 data: key=(parent_canonical,dd,U)
     and key=child_tuple.
  V5 n=12 sparse-region collapse: search-space (prod invariant-block factorials)
     before vs after true-twin pruning, + canonical2 timing on real level-11->12
     children (the factorial bomb the reference cannot finish).
All numbers computed in-code; results -> verify_results.json.  Single core.
"""
import sys, pickle, json, time, random, math, struct
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import census_n8_lib as L
import peel_memo as PM
import opt_core as O
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))

DATA = Path("C:/Users/user/shop4/data")
OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
R = {}
rng = random.Random(841)

with open(DATA / "peel-n10-level8.pkl", "rb") as f:
    l8 = pickle.load(f)
reps = list(l8.values())
R["level8_parents"] = len(reps)

# ---- V1: equality on >=100k real children ---------------------------------
# pick parents deterministically until we have >=110k children
idx = list(range(len(reps)))
rng.shuffle(idx)
children = []
parents_used = []
for i in idx:
    cs = list(L.expand_children(reps[i], 8))
    children.extend(cs)
    parents_used.append(i)
    if len(children) >= 110000:
        break
R["V1_children_checked"] = len(children)
R["V1_parents_used"] = len(parents_used)
t0 = time.perf_counter()
mism = 0
for c in children:
    if O.canonical2(c, 9) != PM.canonical(c, 9):
        mism += 1
R["V1_canonical_mismatches"] = mism
R["V1_canonical_equal"] = (mism == 0)
# expand2 set equality on 300 parents
ex_mism = 0
for i in parents_used[:300]:
    if set(L.expand_children(reps[i], 8)) != set(O.expand2(reps[i], 8)):
        ex_mism += 1
R["V1_expand_parents_checked"] = min(300, len(parents_used))
R["V1_expand_mismatches"] = ex_mism
R["V1_expand_equal"] = (ex_mism == 0)
print(f"[V1] canonical2==canonical on {len(children)} children: mismatches={mism}; "
      f"expand2 set-equal on {min(300,len(parents_used))} parents: mismatches={ex_mism}",
      flush=True)
assert mism == 0 and ex_mism == 0

# ---- V2: canonical paired speedup -----------------------------------------
t0 = time.perf_counter()
for c in children:
    PM.canonical(c, 9)
t_ref = time.perf_counter() - t0
t0 = time.perf_counter()
for c in children:
    O.canonical2(c, 9)
t_opt = time.perf_counter() - t0
R["V2_canonical_ref_s"] = round(t_ref, 4)
R["V2_canonical_opt_s"] = round(t_opt, 4)
R["V2_canonical_speedup"] = round(t_ref / t_opt, 3)
R["V2_canonical_ref_us_per_call"] = round(t_ref / len(children) * 1e6, 3)
R["V2_canonical_opt_us_per_call"] = round(t_opt / len(children) * 1e6, 3)
print(f"[V2] canonical ref {t_ref:.3f}s opt {t_opt:.3f}s -> x{t_ref/t_opt:.2f} "
      f"({t_ref/len(children)*1e6:.2f} -> {t_opt/len(children)*1e6:.2f} us/call)",
      flush=True)

# ---- V3: expand full generation speedup -----------------------------------
t0 = time.perf_counter()
n_ref = 0
for rep in reps:
    for _ in L.expand_children(rep, 8):
        n_ref += 1
t_ref = time.perf_counter() - t0
t0 = time.perf_counter()
n_opt = 0
for rep in reps:
    for _ in O.expand2(rep, 8):
        n_opt += 1
t_opt = time.perf_counter() - t0
R["V3_expand_ref_children"] = n_ref
R["V3_expand_opt_children"] = n_opt
R["V3_expand_counts_equal"] = (n_ref == n_opt)
R["V3_expand_ref_s"] = round(t_ref, 4)
R["V3_expand_opt_s"] = round(t_opt, 4)
R["V3_expand_speedup"] = round(t_ref / t_opt, 3)
print(f"[V3] expand full gen ref {n_ref} in {t_ref:.3f}s, opt {n_opt} in {t_opt:.3f}s "
      f"-> x{t_ref/t_opt:.2f} (counts equal={n_ref==n_opt})", flush=True)
assert n_ref == n_opt

# ---- V4: memo (b) hit rates -----------------------------------------------
# key1 = (parent_canonical, dd, U) ; key2 = child tuple
seen1 = set(); seen2 = set()
hit1 = hit2 = tot = 0
for i in parents_used:
    rep = reps[i]
    pcf = PM.canonical(rep, 8)
    full = (1 << 8) - 1
    for c in L.expand_children(rep, 8):
        dd = c[8]
        U = 0
        for j in range(8):
            if c[j] & (1 << 8):
                U |= 1 << j
        k1 = (pcf, dd, U)
        if k1 in seen1:
            hit1 += 1
        else:
            seen1.add(k1)
        if c in seen2:
            hit2 += 1
        else:
            seen2.add(c)
        tot += 1
R["V4_memo_total"] = tot
R["V4_memo_key_parent_dd_U_hits"] = hit1
R["V4_memo_key_parent_dd_U_hitrate"] = round(hit1 / tot, 5)
R["V4_memo_key_childtuple_hits"] = hit2
R["V4_memo_key_childtuple_hitrate"] = round(hit2 / tot, 5)
print(f"[V4] memo hit rates over {tot} children: (parent_canon,dd,U)={hit1/tot:.4f} "
      f"child_tuple={hit2/tot:.4f}", flush=True)

# ---- V5: n=12 sparse-region collapse --------------------------------------
# real level-11 reps from the sorted bin (12 bytes each, little-endian masks)
binp = DATA / "peel-n11-level11-sorted.bin"
reps11 = []
if binp.exists():
    fmt11 = struct.Struct("<11H")              # 22B/record, 46,749,427 keys
    fsz = binp.stat().st_size
    cnt = fsz // fmt11.size
    R["V5_level11_total_keys"] = cnt
    step = max(1, cnt // 400)
    with open(binp, "rb") as f:
        for j in range(0, cnt, step):
            f.seek(j * fmt11.size)
            b = f.read(fmt11.size)
            if len(b) < fmt11.size:
                break
            reps11.append(fmt11.unpack(b))
R["V5_level11_sampled"] = len(reps11)

def block_factorials(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    from collections import Counter
    freq = Counter(dinv)
    return math.prod(math.factorial(v) for v in freq.values()), freq

def twin_collapsed_factorials(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    from collections import Counter
    # group by (dinv, down, up): true twins collapse to 1
    key = [(dinv[i], down[i], up[i]) for i in range(n)]
    freq = Counter(key)
    return math.prod(math.factorial(v) for v in freq.values())

ss_before = []; ss_after = []; t_opt12 = 0.0; n12 = 0
ref12_done = 0; t_ref12 = 0.0
for rep in reps11[:120]:
    for c in L.expand_children(rep, 11):
        b, _ = block_factorials(c, 12)
        a = twin_collapsed_factorials(c, 12)
        ss_before.append(b); ss_after.append(a)
        t0 = time.perf_counter()
        O.canonical2(c, 12)
        t_opt12 += time.perf_counter() - t0
        n12 += 1
        if ref12_done < 12 and t_ref12 < 25.0 and b <= 200000:
            t0 = time.perf_counter()
            PM.canonical(c, 12)
            dt = time.perf_counter() - t0
            t_ref12 += dt
            ref12_done += 1
            if dt > 10.0:                      # one intractable call: stop ref timing
                ref12_done = 12
        if n12 >= 4000:
            break
    if n12 >= 4000:
        break
if n12:
    import statistics
    R["V5_n12_children"] = n12
    R["V5_searchspace_before_median"] = int(statistics.median(ss_before))
    R["V5_searchspace_after_median"] = int(statistics.median(ss_after))
    R["V5_searchspace_before_max"] = max(ss_before)
    R["V5_searchspace_after_max"] = max(ss_after)
    R["V5_searchspace_reduction_median"] = round(
        statistics.median([b / a for b, a in zip(ss_before, ss_after)]), 2)
    R["V5_canonical2_opt_us_per_call"] = round(t_opt12 / n12 * 1e6, 3)
    R["V5_canonical_ref_us_per_call_bounded"] = round(t_ref12 / max(1, ref12_done) * 1e6, 3)
    R["V5_canonical_ref_calls_timed"] = ref12_done
    R["V5_n12_speedup_bounded"] = round((t_ref12 / max(1, ref12_done)) / (t_opt12 / n12), 2)
    print(f"[V5] n=12 sparse: {n12} children; search-space median "
          f"{R['V5_searchspace_before_median']} -> {R['V5_searchspace_after_median']} "
          f"(x{R['V5_searchspace_reduction_median']}); canonical2 "
          f"{R['V5_canonical2_opt_us_per_call']}us vs ref "
          f"{R['V5_canonical_ref_us_per_call_bounded']}us (bounded {ref12_done}) "
          f"-> x{R['V5_n12_speedup_bounded']}", flush=True)

R["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")
with open(OUT / "verify_results.json", "w") as f:
    json.dump(R, f, indent=1)
print(f"\nsaved -> {OUT/'verify_results.json'}", flush=True)
print("ALL EQUALITY FACES PASS" if (R["V1_canonical_equal"] and R["V1_expand_equal"]
      and R["V3_expand_counts_equal"]) else "EQUALITY FAILURE", flush=True)

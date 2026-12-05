#!/usr/bin/env python3
"""prof1.py — PROFILE the census hot core on REAL level-8->9 data (GP841: all
numbers computed in-code).  Single core, load-law compliant (<120 s target).

Phases:
  A  full expand pass over all 16,999 level-8 parents (assert 1,857,709 children)
  B  canonical() timing on ~130k real children (1200 sampled parents)
  C  search-space (prod of invariant-block factorials) distribution, 30k sample
  D  cProfile hotspot breakdown of canonical(), 15k children
  E  aut_count distribution on ALL level-8 reps + child-weighted orbit potential
  F  memo experiment (b): key=(parent_canonical, ideal_mask dd, upset U) hit rate
  G  tight-test baseline: ideal_face vs ideal_face2 on 2000 level-9 reps
"""
import json, math, pickle, random, sys, time, cProfile, pstats, io
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as D
import census_n8_lib as L
import peel_memo as PM

DATA = Path("C:/Users/user/shop4/data")
OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
OUT.mkdir(parents=True, exist_ok=True)
R = {}
t_start = time.time()

with open(DATA / "peel-n10-level8.pkl", "rb") as f:
    l8 = pickle.load(f)
assert len(l8) == 16999, len(l8)
items8 = list(l8.items())          # (canonical, rep) insertion order
reps8 = [rep for _, rep in items8]

# ---- A: full expand pass -----------------------------------------------------
t0 = time.time()
fanout = []
total_children = 0
for rep in reps8:
    c = 0
    for _child in L.expand_children(rep, 8):
        c += 1
    fanout.append(c)
    total_children += c
tA = time.time() - t0
assert total_children == 1857709, total_children
R["A_expand_full"] = {
    "parents": len(reps8), "children": total_children, "seconds": round(tA, 3),
    "us_per_child": round(tA / total_children * 1e6, 3),
    "us_per_parent": round(tA / len(reps8) * 1e6, 2),
    "fanout_min": min(fanout), "fanout_max": max(fanout),
    "fanout_mean": round(total_children / len(reps8), 2),
}
print(f"[A] expand full: {total_children} children from {len(reps8)} parents "
      f"in {tA:.2f}s = {tA/total_children*1e6:.2f} us/child", flush=True)

# ---- B: canonical timing on real children ------------------------------------
rng = random.Random(841)
idxB = sorted(rng.sample(range(len(reps8)), 1200))
t0 = time.time()
childrenB = []
parent_of = []
for i in idxB:
    cf, rep = items8[i]
    for child in L.expand_children(rep, 8):
        childrenB.append(child)
        parent_of.append(cf)
t_expand_B = time.time() - t0
t0 = time.time()
acc = 0
canon = PM.canonical
for child in childrenB:
    acc += hash(canon(child, 9))
tB = time.time() - t0
R["B_canonical"] = {
    "children": len(childrenB), "seconds": round(tB, 3),
    "us_per_call": round(tB / len(childrenB) * 1e6, 3),
    "expand_seconds": round(t_expand_B, 3),
    "hash_acc": acc,
}
print(f"[B] canonical: {len(childrenB)} children in {tB:.2f}s = "
      f"{tB/len(childrenB)*1e6:.2f} us/call (expand {t_expand_B:.2f}s)", flush=True)

# ---- C: search-space distribution --------------------------------------------
POPC = PM.POPCOUNT
def search_space(down, n):
    up = PM.up_masks(down, n)
    dinv = [(POPC[down[i]], POPC[up[i]]) for i in range(n)]
    classes = sorted(set(dinv))
    sizes = sorted((sum(1 for i in range(n) if dinv[i] == cl) for cl in classes),
                   reverse=True)
    Lsp = 1
    for s in sizes:
        Lsp *= math.factorial(s)
    return Lsp, tuple(sizes)

idxC = sorted(rng.sample(range(len(childrenB)), 30000))
t0 = time.time()
hist_L = {}
hist_sig = {}
for i in idxC:
    Lsp, sig = search_space(childrenB[i], 9)
    b = "1" if Lsp == 1 else ("2-6" if Lsp <= 6 else ("7-120" if Lsp <= 120 else ">120"))
    hist_L[b] = hist_L.get(b, 0) + 1
    hist_sig[sig] = hist_sig.get(sig, 0) + 1
tC = time.time() - t0
R["C_search_space"] = {
    "sampled": len(idxC), "seconds": round(tC, 3),
    "L_buckets": hist_L,
    "frac_L1": round(hist_L.get("1", 0) / len(idxC), 4),
    "top_block_signatures": sorted(
        [{"sizes": list(k), "count": v} for k, v in hist_sig.items()],
        key=lambda d: -d["count"])[:12],
}
print(f"[C] search space: frac L==1 = {R['C_search_space']['frac_L1']}, "
      f"buckets={hist_L}", flush=True)

# ---- D: cProfile hotspots ------------------------------------------------------
idxD = idxC[:15000]
pr = cProfile.Profile()
pr.enable()
for i in idxD:
    canon(childrenB[i], 9)
pr.disable()
s = io.StringIO()
ps = pstats.Stats(pr, stream=s).sort_stats("tottime")
ps.print_stats(18)
prof_txt = s.getvalue()
(OUT / "prof1-cprofile.txt").write_text(prof_txt)
R["D_cprofile"] = {"children": len(idxD), "file": "prof1-cprofile.txt"}
print("[D] cProfile saved -> prof1-cprofile.txt", flush=True)
print(prof_txt[:2600], flush=True)

# ---- E: aut_count distribution + orbit potential -------------------------------
t0 = time.time()
auts = []
hist_aut = {}
for rep in reps8:
    a = PM.aut_count(rep, 8)
    auts.append(a)
    hist_aut[a] = hist_aut.get(a, 0) + 1
tE = time.time() - t0
w = sum(f * a for f, a in zip(fanout, auts))
R["E_aut"] = {
    "reps": len(reps8), "seconds": round(tE, 3),
    "aut_hist": dict(sorted(hist_aut.items())),
    "child_weighted_mean_aut": round(w / total_children, 4),
    "orbit_reduction_upper_bound": round(w / total_children, 4),
    "frac_aut1": round(hist_aut.get(1, 0) / len(reps8), 4),
}
print(f"[E] aut: frac|Aut|=1 {R['E_aut']['frac_aut1']}, child-weighted mean "
      f"{R['E_aut']['child_weighted_mean_aut']} in {tE:.2f}s", flush=True)

# ---- F: memo hit rate (b) -------------------------------------------------------
t0 = time.time()
seen_key = set()
seen_child = set()
hits_key = hits_child = 0
bit8 = 1 << 8
for child, pcf in zip(childrenB, parent_of):
    dd = child[8]
    U = 0
    for i in range(8):
        if child[i] & bit8:
            U |= 1 << i
    key = (pcf, dd, U)
    if key in seen_key:
        hits_key += 1
    else:
        seen_key.add(key)
    if child in seen_child:
        hits_child += 1
    else:
        seen_child.add(child)
tF = time.time() - t0
R["F_memo"] = {
    "children": len(childrenB), "seconds": round(tF, 3),
    "hits_parent_ideal_upset_key": hits_key,
    "hits_exact_child_tuple": hits_child,
    "hit_rate": round(hits_key / len(childrenB), 6),
}
print(f"[F] memo hits: (parent,dd,U)={hits_key} exact-child={hits_child} "
      f"of {len(childrenB)}", flush=True)

# ---- G: tight-test baseline ------------------------------------------------------
with open(DATA / "peel-n10-level9.pkl", "rb") as f:
    l9 = pickle.load(f)
assert len(l9) == 183231
reps9 = list(l9.values())
idxG = sorted(rng.sample(range(len(reps9)), 2000))
def tight_pairloop(total, cnt, n):
    nfair = 0
    for x in range(n):
        base = x * n
        for y in range(x + 1, n):
            c3 = 3 * cnt[base + y]
            if total <= c3 <= 2 * total:
                if c3 != total and c3 != 2 * total:
                    return False
                nfair += 1
    return nfair > 0
t0 = time.time(); acc1 = 0; tight1 = 0
for i in idxG:
    f = D.ideal_face(reps9[i], 9)
    acc1 += f["total"]
    tight1 += tight_pairloop(f["total"], f["cnt"], 9)
tG1 = time.time() - t0
t0 = time.time(); acc2 = 0; tight2 = 0
for i in idxG:
    f = D.ideal_face2(reps9[i], 9)
    acc2 += f["total"]
    tight2 += tight_pairloop(f["total"], f["cnt"], 9)
tG2 = time.time() - t0
assert acc1 == acc2 and tight1 == tight2
R["G_tight_baseline"] = {
    "reps": len(idxG),
    "ideal_face_s": round(tG1, 3), "ideal_face2_s": round(tG2, 3),
    "us_per_class_face": round(tG1 / len(idxG) * 1e6, 1),
    "us_per_class_face2": round(tG2 / len(idxG) * 1e6, 1),
    "speedup_face2": round(tG1 / tG2, 3),
    "ext_acc_equal": acc1 == acc2, "tight_found": tight1,
}
print(f"[G] tight baseline: ideal_face {tG1/len(idxG)*1e6:.0f} us/class vs "
      f"ideal_face2 {tG2/len(idxG)*1e6:.0f} us/class (x{tG1/tG2:.2f})", flush=True)

R["wall_s"] = round(time.time() - t_start, 3)
R["interpreter"] = sys.version
with open(OUT / "prof1-faces.json", "w") as f:
    json.dump(R, f, indent=1)
print(f"[done] wall={R['wall_s']}s -> prof1-faces.json", flush=True)

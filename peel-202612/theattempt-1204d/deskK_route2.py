#!/usr/bin/env python3
"""deskK_route2.py -- Route 2: lift-or-create via the canonical deletion.

 R2a  reweighting identity p_Q = lam*p_P + (1-lam)*mu verified on ALL 76
      maximal deletions of the 58 interior-free lists (exact Fractions).
 R2b  created-pair face: for each interior-free Q, each maximal z, pairs
      interior in P=Q-z but extreme in Q. Record p_Q, p_P, lam, mu.
      Claim CREATION-FROM-BOUNDARY: p_Q in {1/3,2/3} (verified n<=9).
 R2c  general-census probe (n<=8): created pairs with p_Q NOT in {1/3,2/3}
      exist for general (non-interior-free) posets -> smallest witness.
      Shows CREATION-FROM-BOUNDARY needs the interior-free hypothesis.
 R2d  monotonicity probes on full census n<=7:
      (i)  x || z  =>  p_{Q-z}(x,y) >= p_Q(x,y)   [FALSE: find counterexample]
      (ii) x,y || z => p_{Q-z}(x,y) = p_Q(x,y)    [FALSE: find counterexample]
 R2e  canonical z* badness on the lists: z* is the unique good deletion;
      the 18 bad deletions are exactly the non-z* maximal elements.
Writes deskK_route2.json.
"""
import sys, time, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204d")
import deskK_lib as K

t0 = time.time()
res = {}
lists = K.load_ifree()
BND = {Fraction(1, 3), Fraction(2, 3)}

# ---------------------------------------------------------------- R2a + R2b + R2e
r2 = {"deletions": 0, "identity_ok": 0, "identity_bad": [],
      "created_pairs": [], "creation_nonboundary": [],
      "bad_deletions": 0, "zstar_good": 0, "zstar_bad": []}
for n, posets in lists.items():
    for P in posets:
        mx = K.maximal(P, n)
        zs = K.canonical_zstar(P, n)
        good = K.good_max_deletions(P, n)
        if len(mx) >= 2:
            if zs in good: r2["zstar_good"] += 1
            else: r2["zstar_bad"].append([n, list(P)])
        for z in mx:
            r2["deletions"] += 1
            Pm = K.delete(P, n, z)
            m = n - 1
            try:
                rw = K.reweight_identity(P, n, z)
                r2["identity_ok"] += 1
            except AssertionError as e:
                r2["identity_bad"].append([n, list(P), z, str(e)]); continue
            ipP = {(x, y): v for x, y, v in K.interior_pairs(Pm, m)}
            _, pQ = K.prob_matrix(P, n)
            keep = [i for i in range(n) if i != z]
            is_good = K.is_chain(Pm, m) or K.interior_free(Pm, m)
            if not is_good: r2["bad_deletions"] += 1
            for (a, b), vP in ipP.items():
                x, y = keep[a], keep[b]
                vQ = pQ[x][y]
                mu = rw["pairs"].get((x, y), (None, None, None))[2]
                rec = {"n": n, "down": list(P), "z": z, "x": x, "y": y,
                       "pQ": str(vQ), "pP": str(vP), "lam": str(rw["lam"]),
                       "mu": str(mu), "z_is_zstar": z == zs}
                r2["created_pairs"].append(rec)
                if vQ not in BND:
                    r2["creation_nonboundary"].append(rec)
res["R2_lists"] = r2
print("[R2 lists] deletions", r2["deletions"], "identity ok", r2["identity_ok"],
      "bad", len(r2["identity_bad"]), "; created pairs", len(r2["created_pairs"]),
      "nonboundary", len(r2["creation_nonboundary"]), "; bad deletions",
      r2["bad_deletions"], "; z* good", r2["zstar_good"], "bad", len(r2["zstar_bad"]),
      flush=True)

# ---------------------------------------------------------------- R2c (general census n<=8)
levels = K.census_levels(8)
r2c = {"posets": 0, "created_total": 0, "nonboundary": 0, "smallest": None,
       "pQ_hist": {}}
for n in range(2, 9):
    for P in levels[n]:
        r2c["posets"] += 1
        _, pQ = K.prob_matrix(P, n)
        for z in K.maximal(P, n):
            Pm = K.delete(P, n, z); m = n - 1
            keep = [i for i in range(n) if i != z]
            for a, b, vP in K.interior_pairs(Pm, m):
                x, y = keep[a], keep[b]
                vQ = pQ[x][y]
                if vQ in BND or vQ == Fraction(0) or vQ == Fraction(1):
                    continue   # only count genuinely created (extreme-in-Q, interior-in-P)
                # vQ extreme (<=1/3 or >=2/3) but not boundary, interior in P
                if Fraction(1,3) < vQ < Fraction(2,3):
                    continue   # already interior in Q: not "created"
                r2c["created_total"] += 1
                key = str(vQ)
                r2c["pQ_hist"][key] = r2c["pQ_hist"].get(key, 0) + 1
                if vQ not in BND:
                    r2c["nonboundary"] += 1
                    if r2c["smallest"] is None:
                        r2c["smallest"] = {"n": n, "down": list(P), "z": z,
                                           "x": x, "y": y, "pQ": str(vQ), "pP": str(vP)}
res["R2c_general"] = r2c
print("[R2c] census n<=8:", r2c["posets"], "posets; created", r2c["created_total"],
      "nonboundary", r2c["nonboundary"], "smallest", r2c["smallest"], flush=True)

# ---------------------------------------------------------------- R2d (monotonicity probes n<=7)
levels7 = K.census_levels(7)
r2d = {"mono_i_checked": 0, "mono_i_false": [], "mono_ii_checked": 0, "mono_ii_false": []}
for n in range(2, 8):
    for P in levels7[n]:
        _, pQ = K.prob_matrix(P, n)
        for z in K.maximal(P, n):
            Pm = K.delete(P, n, z); m = n - 1
            _, pP = K.prob_matrix(Pm, m)
            keep = [i for i in range(n) if i != z]
            idx = {v: k for k, v in enumerate(keep)}
            for a in range(m):
                for b in range(m):
                    if a == b: continue
                    x, y = keep[a], keep[b]
                    if pP[a][b] is None: continue
                    xz_inc = not ((P[z] >> x) & 1) and not ((P[x] >> z) & 1)
                    yz_inc = not ((P[z] >> y) & 1) and not ((P[y] >> z) & 1)
                    if xz_inc:
                        r2d["mono_i_checked"] += 1
                        if pP[a][b] < pQ[x][y] and len(r2d["mono_i_false"]) < 5:
                            r2d["mono_i_false"].append({"n": n, "down": list(P),
                                "z": z, "x": x, "y": y, "pQ": str(pQ[x][y]), "pP": str(pP[a][b])})
                    if xz_inc and yz_inc:
                        r2d["mono_ii_checked"] += 1
                        if pP[a][b] != pQ[x][y] and len(r2d["mono_ii_false"]) < 5:
                            r2d["mono_ii_false"].append({"n": n, "down": list(P),
                                "z": z, "x": x, "y": y, "pQ": str(pQ[x][y]), "pP": str(pP[a][b])})
res["R2d_monotonicity"] = r2d
print("[R2d] mono(i) checked", r2d["mono_i_checked"], "counterexamples",
      len(r2d["mono_i_false"]), "; mono(ii) checked", r2d["mono_ii_checked"],
      "counterexamples", len(r2d["mono_ii_false"]), flush=True)

res["seconds"] = round(time.time() - t0, 1)
K.save("deskK_route2.json", res)
print("[done] deskK_route2.json in", res["seconds"], "s", flush=True)

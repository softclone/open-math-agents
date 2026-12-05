#!/usr/bin/env python3
"""deskK_minimal.py -- minimal-counterexample structure rig for GAP-PEEL.

Faces (all numbers in code, GP841):
 M1  58 interior-free lists n<=9: BC recognition, width, height, |Aut|, |Min|,|Max|.
 M2  every interior-free induced subposet of every interior-free Q (n<=9) is BC.
 M3  SP face: all 58 N-free; parallel step factors {chain2,chain1} (Theorem X);
     series step factors interior-free.
 M4  K-SLOT lemma on FULL census n<=9, |Max|=2:
       p(a,b) > 1/2  =>  not (I_b subseteq I_a);
       I_b subseteq I_a  =>  p(a,b) <= 1/2, equality iff I_a = I_b.
     interior-free |Max|=2: I_a subsetneq I_b (a = prec-least maximal).
 M5  |Max|=2 two-point structure on the lists: R = Q-{a,b}; Q-a = R+b, Q-b = R+a.
 M6  block-chain model face at n=12 (59 forms): interior-free, unique good peel.
Writes deskK_minimal.json.
"""
import sys, time, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204d")
import deskK_lib as K

t0 = time.time()
res = {}
lists = K.load_ifree()

# ---------------------------------------------------------------- M1
m1 = {"n_posets": 0, "non_bc": [], "width_gt2": [], "aut_gt1": [],
      "minmax": {}, "height_hist": {}}
for n, posets in lists.items():
    for P in posets:
        m1["n_posets"] += 1
        if K.recognize(P) is None: m1["non_bc"].append([n, list(P)])
        w = K.width(P, n)
        if w > 2: m1["width_gt2"].append([n, list(P), w])
        na = len(K.aut_perms(P, n))
        if na != 1: m1["aut_gt1"].append([n, list(P), na])
        h = K.height(P, n)
        m1["height_hist"][str(h)] = m1["height_hist"].get(str(h), 0) + 1
        key = f"{len(K.minimal(P,n))},{len(K.maximal(P,n))}"
        m1["minmax"][key] = m1["minmax"].get(key, 0) + 1
res["M1"] = m1
print("[M1]", m1["n_posets"], "posets; nonBC", len(m1["non_bc"]),
      "width>2", len(m1["width_gt2"]), "aut>1", len(m1["aut_gt1"]), flush=True)

# ---------------------------------------------------------------- M2
m2 = {"subposets_scanned": 0, "interior_free_sub": 0, "non_bc": []}
for n, posets in lists.items():
    for P in posets:
        for mask in range(1, 1 << n):
            S = [i for i in range(n) if (mask >> i) & 1]
            if len(S) < 2: continue
            sub = K.induced(P, S)
            m2["subposets_scanned"] += 1
            if K.interior_free(sub, len(S)):
                m2["interior_free_sub"] += 1
                if K.recognize(sub) is None:
                    m2["non_bc"].append([n, list(P), S])
res["M2"] = m2
print("[M2] scanned", m2["subposets_scanned"], "subposets;",
      m2["interior_free_sub"], "interior-free; nonBC", len(m2["non_bc"]), flush=True)

# ---------------------------------------------------------------- M3
m3 = {"n_sp": 0, "non_sp": [], "parallel_steps": 0, "parallel_bad": [],
      "series_steps": 0, "series_bad": []}
for n, posets in lists.items():
    for P in posets:
        if K.is_SP(P, n): m3["n_sp"] += 1
        else: m3["non_sp"].append([n, list(P)])
        comps = K.components(P, n)
        if len(comps) >= 2:
            m3["parallel_steps"] += 1
            sizes = sorted(len(c) for c in comps)
            # Theorem X: interior-free parallel => {chain2, chain1}
            ok = (sizes == [1, 2] and
                  all(K.is_chain(K.induced(P, c), len(c)) for c in comps))
            if not ok: m3["parallel_bad"].append([n, list(P), sizes])
        sp = K.series_split(P, n)
        if sp is not None:
            m3["series_steps"] += 1
            I, C = sp
            dI, dC = K.induced(P, I), K.induced(P, C)
            if not (K.interior_free(dI, len(I)) and K.interior_free(dC, len(C))):
                m3["series_bad"].append([n, list(P)])
res["M3"] = m3
print("[M3] SP", m3["n_sp"], "/ 58; parallel steps", m3["parallel_steps"],
      "bad", len(m3["parallel_bad"]), "; series steps", m3["series_steps"],
      "bad", len(m3["series_bad"]), flush=True)

# ---------------------------------------------------------------- M4 (full census)
print("[M4] loading full census n<=9 ...", flush=True)
levels = K.all_reps(9)
m4 = {"max2_posets": 0, "slot_violations": [], "eq_half_iff_equal_viol": [],
      "ifree_max2": 0, "ifree_ideal_viol": [], "p_gt_half_examples": 0}
for n in range(2, 10):
    for P in levels[n]:
        mx = K.maximal(P, n)
        if len(mx) != 2: continue
        m4["max2_posets"] += 1
        a, b = mx
        Ia, Ib = P[a], P[b]
        _, p = K.prob_matrix(P, n)
        pab = p[a][b]
        nested_ba = (Ib & ~Ia) == 0      # I_b subseteq I_a
        if pab > Fraction(1, 2):
            m4["p_gt_half_examples"] += 1
            if nested_ba:
                m4["slot_violations"].append([n, list(P), a, b, str(pab)])
        if nested_ba:
            # p <= 1/2, equality iff I_a == I_b
            if pab > Fraction(1, 2):
                m4["slot_violations"].append([n, list(P), a, b, str(pab)])
            if (pab == Fraction(1, 2)) != (Ia == Ib):
                m4["eq_half_iff_equal_viol"].append([n, list(P), a, b, str(pab)])
        if K.interior_free(P, n):
            m4["ifree_max2"] += 1
            # a = prec-least maximal => I_a subsetneq I_b
            ol = K.prec_order(P, n)
            za = next(x for x in ol if x in mx)
            zb = b if za == a else a
            if not ((P[za] & ~P[zb]) == 0 and P[za] != P[zb]):
                m4["ifree_ideal_viol"].append([n, list(P), za, zb])
res["M4"] = m4
print("[M4] |Max|=2 posets:", m4["max2_posets"], "; slot violations",
      len(m4["slot_violations"]), "; eq-half viol", len(m4["eq_half_iff_equal_viol"]),
      "; ifree |Max|=2:", m4["ifree_max2"], "ideal viol", len(m4["ifree_ideal_viol"]),
      flush=True)

# ---------------------------------------------------------------- M5
m5 = {"cases": []}
for n, posets in lists.items():
    for P in posets:
        mx = K.maximal(P, n)
        if len(mx) != 2: continue
        ol = K.prec_order(P, n)
        a = next(x for x in ol if x in mx)
        b = mx[0] if mx[1] == a else mx[1]
        keepR = [i for i in range(n) if i not in (a, b)]
        R = K.induced(P, keepR)
        d_a = K.delete(P, n, a)   # R + b
        d_b = K.delete(P, n, b)   # R + a
        m5["cases"].append({
            "n": n, "down": list(P), "a": a, "b": b,
            "R_size": len(keepR),
            "R_ifree": K.interior_free(R, len(keepR)) if keepR else True,
            "R_chain": K.is_chain(R, len(keepR)) if keepR else True,
            "Qminus_a_ifree_or_chain": K.interior_free(d_a, n-1) or K.is_chain(d_a, n-1),
            "Qminus_b_ifree_or_chain": K.interior_free(d_b, n-1) or K.is_chain(d_b, n-1),
            "I_a": P[a], "I_b": P[b],
            "iso_deletions": K.iso(d_a, n-1, d_b, n-1),
        })
res["M5"] = m5
print("[M5] |Max|=2 cases:", len(m5["cases"]), flush=True)

# ---------------------------------------------------------------- M6 (n=12 BC models)
import delib as DEL
comps12 = DEL.tight_comps(12)
m6 = {"n_forms": len(comps12), "non_ifree": [], "good_peel_counts": {}}
for comp in comps12:
    P = DEL.block_poset(comp)
    n = sum(comp)
    if not K.interior_free(P, n):
        m6["non_ifree"].append(comp)
    g = len(K.good_max_deletions(P, n))
    m6["good_peel_counts"][str(g)] = m6["good_peel_counts"].get(str(g), 0) + 1
res["M6"] = m6
print("[M6] n=12 BC forms:", m6["n_forms"], "non-ifree", len(m6["non_ifree"]),
      "good-peel histogram", m6["good_peel_counts"], flush=True)

res["seconds"] = round(time.time() - t0, 1)
K.save("deskK_minimal.json", res)
print("[done] deskK_minimal.json written in", res["seconds"], "s", flush=True)

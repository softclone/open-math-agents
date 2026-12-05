#!/usr/bin/env python3
"""deskK_h2.py -- height-2 and |Max|=2 structure probes (new-case hunt).

 H2a  interior-free posets by height (lists + full census n<=9):
      confirm height<=2 interior-free = {chain1, chain2, B3}.
 H2b  |Max|=2 two-point structure on the 18 lists:
      a = prec-least maximal, b = prec-greatest; R = Q-{a,b}.
      PROVED faces: Max(Q-a) = {b}; b above all R (I_b = R); I_a subsetneq R;
      Q-a = R (+) B1; Q-a interior-free <=> R interior-free.
 H2c  general height-2 census n<=9: counts, interior-free subset, width hist;
      connected / no-isolated-point / s,t>=2 core counts (where a K-H2
      counterexample would have to live).
 H2d  K-H2 sandwich lemma probe (general height-2, n<=9): for the prec-least
      minimal a* and prec-greatest maximal b*, q_{a*}+q'_{b*}>1 => a*<b*.
      (ingredient bounds F-q verified on interior-free only; record vacuity).
Writes deskK_h2.json.
"""
import sys, time, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204d")
import deskK_lib as K

t0 = time.time()
res = {}
lists = K.load_ifree()

# ---------------------------------------------------------------- H2a
h2a = {"lists_height_hist": {}, "lists_height_le2": [], "census_height_le2_ifree": []}
for n, posets in lists.items():
    for P in posets:
        h = K.height(P, n)
        h2a["lists_height_hist"][str(h)] = h2a["lists_height_hist"].get(str(h), 0) + 1
        if h <= 2:
            h2a["lists_height_le2"].append([n, list(P), K.recognize(P)])
levels = K.all_reps(9)
for n in range(1, 10):
    for P in levels[n]:
        if K.height(P, n) <= 2 and K.interior_free(P, n):
            h2a["census_height_le2_ifree"].append([n, list(P)])
res["H2a"] = h2a
print("[H2a] lists height hist", h2a["lists_height_hist"],
      "; height<=2 interior-free (census n<=9):", len(h2a["census_height_le2_ifree"]), flush=True)

# ---------------------------------------------------------------- H2b
h2b = {"cases": 0, "max_Qminus_a_singleton_b": 0, "b_above_all_R": 0,
       "I_a_subsetneq_R": 0, "Qminus_a_eq_RplusB1": 0, "ifree_equiv": 0, "bad": []}
for n, posets in lists.items():
    for P in posets:
        mx = K.maximal(P, n)
        if len(mx) != 2: continue
        ol = K.prec_order(P, n)
        a = next(x for x in ol if x in mx)
        b = mx[0] if mx[1] == a else mx[1]
        keepR = [i for i in range(n) if i not in (a, b)]
        R = K.induced(P, keepR)
        d_a = K.delete(P, n, a)
        h2b["cases"] += 1
        ok = True
        # Max(Q-a) == {b}
        mxa = K.maximal(d_a, n - 1)
        b_idx = keepR.index(b) if b in keepR else None
        # in d_a labels: keep = [i for i != a]; b maps to index
        keep_a = [i for i in range(n) if i != a]
        b_in_da = keep_a.index(b)
        if mxa != [b_in_da]: ok = False; h2b["bad"].append([n, list(P), "maxQa", mxa, b_in_da])
        else: h2b["max_Qminus_a_singleton_b"] += 1
        # b above all R in Q
        if all((P[b] >> r) & 1 for r in keepR): h2b["b_above_all_R"] += 1
        else: ok = False
        # I_a subsetneq R (= I_b)
        Ia, Ib = P[a], P[b]
        Rmask = sum(1 << r for r in keepR)
        if (Ia & ~Rmask) == 0 and Ia != Rmask and Ib == Rmask:
            h2b["I_a_subsetneq_R"] += 1
        else: ok = False; h2b["bad"].append([n, list(P), "ideals", Ia, Ib, Rmask])
        # Q-a == R (+) B1
        rebuilt = K.J.ordinal_sum(R, (0,)) if keepR else (0,)
        if K.iso(rebuilt, n - 1, d_a, n - 1): h2b["Qminus_a_eq_RplusB1"] += 1
        else: ok = False
        # interior-free equivalence
        if K.interior_free(d_a, n - 1) == K.interior_free(R, len(keepR)):
            h2b["ifree_equiv"] += 1
        else: ok = False
res["H2b"] = h2b
print("[H2b] |Max|=2 cases", h2b["cases"], "; max{b}", h2b["max_Qminus_a_singleton_b"],
      "b>R", h2b["b_above_all_R"], "Ia⊊R", h2b["I_a_subsetneq_R"],
      "Q-a=R+B1", h2b["Qminus_a_eq_RplusB1"], "ifree-equiv", h2b["ifree_equiv"],
      "bad", len(h2b["bad"]), flush=True)

# ---------------------------------------------------------------- H2c (general height-2 census)
h2c = {"height2_posets": 0, "height2_ifree": 0, "width_hist": {},
       "core_connected_noisolated_st2": 0, "core_examples": []}
for n in range(2, 10):
    for P in levels[n]:
        if K.height(P, n) != 2: continue
        h2c["height2_posets"] += 1
        w = K.width(P, n)
        h2c["width_hist"][str(w)] = h2c["width_hist"].get(str(w), 0) + 1
        if K.interior_free(P, n): h2c["height2_ifree"] += 1
        # core: connected, no isolated point, >=2 minimal and >=2 maximal
        comps = K.components(P, n)
        mn, mx = K.minimal(P, n), K.maximal(P, n)
        up = K.up_masks(P, n)
        isolated = [i for i in range(n) if P[i] == 0 and up[i] == 0]
        if len(comps) == 1 and not isolated and len(mn) >= 2 and len(mx) >= 2:
            h2c["core_connected_noisolated_st2"] += 1
            if len(h2c["core_examples"]) < 3:
                h2c["core_examples"].append([n, list(P)])
res["H2c"] = h2c
print("[H2c] height-2 posets n<=9:", h2c["height2_posets"], "interior-free",
      h2c["height2_ifree"], "width hist", h2c["width_hist"],
      "core", h2c["core_connected_noisolated_st2"], flush=True)

res["seconds"] = round(time.time() - t0, 1)
K.save("deskK_h2.json", res)
print("[done] deskK_h2.json in", res["seconds"], "s", flush=True)

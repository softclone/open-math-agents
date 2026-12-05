#!/usr/bin/env python3
"""deskK_route1.py -- Route 1: F1 run assembly (deskJ section 8, route 1).

On the 58 interior-free lists n<=9:
 R1a  F1 probability total order exists (prec_order != None).
 R1b  FAIR-ADJ face: every F1-adjacent incomparable pair has p = 2/3.
 R1c  RUN-SHAPE face: fair components are singletons (B1) or 3-runs (B3);
      no 2-runs, no >=4-runs; 3-run endpoints comparable (u < w).
 R1d  CROSS-COMP face: elements in different fair components are comparable,
      earlier component below later.
 R1e  ASSEMBLY face: Q = ordinal sum of fair components (each B1/B3);
      reconstructed block composition == recognize(Q).
 R1f  vacuity probe: full census n<=7, posets whose probability relation is a
      total order == interior-free posets (F1 converse); count.
Writes deskK_route1.json.
"""
import sys, time, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204d")
import deskK_lib as K

t0 = time.time()
res = {}
lists = K.load_ifree()

r1 = {"n_posets": 0, "f1_fail": [], "adj_pairs": 0, "adj_nonfair": [],
      "comp_shape_hist": {}, "run_shape_bad": [], "cross_comp_bad": [],
      "assembly_bad": [], "reconstructed": 0}
for n, posets in lists.items():
    for P in posets:
        r1["n_posets"] += 1
        ol = K.prec_order(P, n)
        if ol is None:
            r1["f1_fail"].append([n, list(P)]); continue
        _, p = K.prob_matrix(P, n)
        adj = K.adjacent_incomparable(P, n, ol, p)
        r1["adj_pairs"] += len(adj)
        for x, y, v in adj:
            if v != Fraction(2, 3):
                r1["adj_nonfair"].append([n, list(P), x, y, str(v)])
        comps = K.fair_components(P, n, ol, p)
        sizes = tuple(sorted(len(c) for c in comps))
        r1["comp_shape_hist"][str(sizes)] = r1["comp_shape_hist"].get(str(sizes), 0) + 1
        # run shape: each comp size 1 or 3; size-3 endpoints comparable
        comp_ok = True
        for c in comps:
            if len(c) not in (1, 3): comp_ok = False
            if len(c) == 3:
                u, v, w = ol[c[0]], ol[c[1]], ol[c[2]]
                if not ((P[w] >> u) & 1):   # u < w required
                    comp_ok = False
        if not comp_ok: r1["run_shape_bad"].append([n, list(P), sizes])
        # cross-component comparability + direction
        pos = {x: k for k, x in enumerate(ol)}
        comp_of = {}
        for ci, c in enumerate(comps):
            for k in c: comp_of[ol[k]] = ci
        cross_ok = True
        for x in range(n):
            for y in range(n):
                if x == y or comp_of[x] == comp_of[y]: continue
                cx, cy = comp_of[x], comp_of[y]
                # earlier component (smaller position) must be below
                if pos[x] < pos[y]:
                    if not ((P[y] >> x) & 1): cross_ok = False
                else:
                    if not ((P[x] >> y) & 1): cross_ok = False
        if not cross_ok: r1["cross_comp_bad"].append([n, list(P)])
        # assembly: ordinal sum of components in F1 order
        if comp_ok and cross_ok:
            comp_sizes = [len(c) for c in comps]   # already in F1 order
            rebuilt = K.J.block_chain(comp_sizes)
            if K.iso(rebuilt, n, P, n):
                r1["reconstructed"] += 1
            else:
                r1["assembly_bad"].append([n, list(P), comp_sizes])
res["R1_lists"] = r1
print("[R1 lists]", r1["n_posets"], "posets; adj pairs", r1["adj_pairs"],
      "nonfair", len(r1["adj_nonfair"]), "; run-shape bad", len(r1["run_shape_bad"]),
      "; cross bad", len(r1["cross_comp_bad"]), "; reconstructed", r1["reconstructed"],
      "; assembly bad", len(r1["assembly_bad"]), flush=True)

# R1f vacuity probe on full census n<=7
levels = K.census_levels(7)
r1f = {"posets": 0, "f1_total": 0, "interior_free": 0, "f1_total_not_ifree": []}
for n in range(1, 8):
    for P in levels[n]:
        r1f["posets"] += 1
        ifree = K.interior_free(P, n)
        if ifree: r1f["interior_free"] += 1
        total, p = K.prob_matrix(P, n)
        prec = K.F.build_prec(P, n, p)
        ok, _ = K.F.is_total_order(prec, n)
        if ok:
            r1f["f1_total"] += 1
            if not ifree: r1f["f1_total_not_ifree"].append([n, list(P)])
res["R1f_vacuity"] = r1f
print("[R1f] census n<=7:", r1f["posets"], "posets; F1-total", r1f["f1_total"],
      "= interior-free", r1f["interior_free"], "; mismatch",
      len(r1f["f1_total_not_ifree"]), flush=True)

res["seconds"] = round(time.time() - t0, 1)
K.save("deskK_route1.json", res)
print("[done] deskK_route1.json in", res["seconds"], "s", flush=True)

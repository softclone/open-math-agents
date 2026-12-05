#!/usr/bin/env python3
"""deskL_probe.py -- exploratory probes for K-2PT (GP841).

P1  K-SLOT:  |Max|=2, I_b subset I_a  =>  p(a,b) <= 1/2, equality iff Ia==Ib.
P2  MONO:    x<y, z || x, z || y  =>  p(x,z) >= p(y,z)      (standard lemma).
P3  22CHECK: induced 2+2 {al<a, be<b} with a,b maximal: are all four cross
             pairs extreme?  (tests a possible '2+2 lemma')
P4  CELLS:   interior-free |Max|=2 cells: A,B emptiness, R structure.
P5  CREATE:  interior-free Q, maximal z, created pairs: p_P=1/2, lam=2/3?
"""
import sys, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import maximal, downset, prob_matrix, comparables, faces, interior_free

def main(nmax=7):
    lv = D.levels(nmax)
    res = {}

    # ---------------- P1 K-SLOT
    p1 = dict(scanned=0, n_Imax=0, viol=0, eq_viol=0, eq_cases=0,
              p_gt_half=0)
    for n in range(2, nmax + 1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            p1["scanned"] += 1
            tot, p = prob_matrix(P, n)
            a, b = mx
            Ia, Ib = downset(P, a), downset(P, b)
            if Ib <= Ia:
                p1["n_Imax"] += 1
                if p[a][b] > Fraction(1, 2): p1["viol"] += 1
                if p[a][b] == Fraction(1, 2):
                    p1["eq_cases"] += 1
                    if Ia != Ib: p1["eq_viol"] += 1
            if Ia <= Ib:
                if p[a][b] > Fraction(1, 2): pass
            if p[a][b] > Fraction(1, 2): p1["p_gt_half"] += 1
    res["P1_kslot"] = p1

    # ---------------- P2 MONO
    p2 = dict(checks=0, viol=0, witness=[])
    for n in range(3, nmax + 1):
        for P in lv[n]:
            tot, p = prob_matrix(P, n)
            for y in range(n):
                for x in range(n):
                    if not ((P[y] >> x) & 1): continue     # x < y
                    for z in range(n):
                        if z in (x, y): continue
                        if comparables(P, x, z) or comparables(P, y, z): continue
                        p2["checks"] += 1
                        if p[x][z] < p[y][z]:
                            p2["viol"] += 1
                            if len(p2["witness"]) < 5:
                                p2["witness"].append((n, list(P), x, y, z,
                                                      str(p[x][z]), str(p[y][z])))
    res["P2_mono"] = p2

    # ---------------- P3 induced 2+2 with both tops maximal
    p3 = dict(configs=0, all_extreme=0, witness=[])
    for n in range(4, nmax + 1):
        for P in lv[n]:
            mx = set(maximal(P, n))
            if len(mx) != 2: continue
            a, b = sorted(mx)
            # alpha < a, beta < b, alpha||beta, alpha||b, beta||a   (a||b given)
            for al in downset(P, a):
                if comparables(P, al, b): continue
                for be in downset(P, b):
                    if comparables(P, be, a): continue
                    if comparables(P, al, be): continue
                    p3["configs"] += 1
                    tot, p = prob_matrix(P, n)
                    pairs = [(al, be), (al, b), (a, be), (a, b)]
                    ok = all(not (Fraction(1,3) < p[x][y] < Fraction(2,3))
                             and not (Fraction(1,3) < p[y][x] < Fraction(2,3))
                             for x, y in pairs)
                    if ok:
                        p3["all_extreme"] += 1
                        if len(p3["witness"]) < 5:
                            p3["witness"].append((n, list(P), al, be,
                                                  [str(p[x][y]) for x, y in pairs]))
    res["P3_22"] = p3

    # ---------------- P4 interior-free |Max|=2 cells
    p4 = dict(cells=0, rows=[])
    for n in range(2, nmax + 1):
        for P in lv[n]:
            if len(maximal(P, n)) != 2: continue
            if not interior_free(P, n): continue
            p4["cells"] += 1
            S = D.two_max_structure(P, n)
            a, b, pab = D.two_max_order(P, n)
            R = tuple(P[i] & D.mask_of(S["R"]) for i in sorted(S["R"]))
            # relabel R
            keep = sorted(S["R"])
            Rr = D.restrict(P, keep)
            p4["rows"].append(dict(n=n, P=list(P), a=S["a"], b=S["b"],
                                   pab=str(pab), A=sorted(S["A"]),
                                   B=sorted(S["B"]), C=sorted(S["C"]),
                                   R_ifree=interior_free(Rr, len(keep)),
                                   R_is_chain=D.is_chain(Rr, len(keep))))
    res["P4_cells"] = p4
    D.save("deskL_probe.json", res)
    print(json.dumps({k: (v if k != "P4_cells" else
                          {kk: vv for kk, vv in v.items() if kk != "rows"})
                      for k, v in res.items()}, indent=1))
    print("P4 rows:")
    for r in p4["rows"]:
        print(r)

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)

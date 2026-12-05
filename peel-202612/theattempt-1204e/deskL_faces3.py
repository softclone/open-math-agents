#!/usr/bin/env python3
"""deskL_faces3.py -- mechanism receipts for the K-2PT-U2 wall (GP841).

F9  |U| = 2, A = empty, I_b = R, p(a,b) >= 2/3, exactly ONE interior pair:
    classify that pair (a-pair / R-pair straddling U and I_a / R-pair inside U).
F10 with |U| >= 2: how often are ALL (a,y) (y in U) extreme, and what is
    max p(a,b) then?  (tests whether the (a,y) pairs alone could close U2)
F11 |U| >= 2: minimum number of interior pairs as a function of m
    (the "how far from interior-free" profile).
"""
import sys, json
from fractions import Fraction
from collections import Counter, defaultdict
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import faces, prob_matrix
from deskL_verify import downsets

def main(mmax=6):
    lv = D.levels(mmax)
    f9 = Counter(); f9_ex = []
    f10 = dict(triples=0, all_a_ext=0, all_a_ext_p_ge=0, max_pab_all_ext=Fraction(0),
               max_pab_all_ext_str="0")
    f11 = defaultdict(lambda: dict(n=0, min_int=10**9))
    for m in range(2, mmax + 1):
        for R in lv[m]:
            full = (1 << m) - 1
            for Ia in downsets(R, m):
                U = full & ~Ia
                r = bin(U).count("1")
                if r < 2: continue
                Q = tuple(R) + (Ia, full)
                n = m + 2
                fq = faces(Q, n)
                k = len(fq["interior"])
                tot, p = prob_matrix(Q, n)
                f11[r]["n"] += 1
                if k < f11[r]["min_int"]: f11[r]["min_int"] = k
                f10["triples"] += 1
                ext = all(not (Fraction(1,3) < p[m][y] < Fraction(2,3))
                          for y in range(m) if (U >> y) & 1)
                if ext:
                    f10["all_a_ext"] += 1
                    v = p[m][m+1]
                    if v > f10["max_pab_all_ext"]:
                        f10["max_pab_all_ext"] = v
                    if v >= Fraction(2, 3): f10["all_a_ext_p_ge"] += 1
                if r == 2 and k == 1 and p[m][m+1] >= Fraction(2, 3):
                    x, y, v = fq["interior"][0]
                    if x == m or y == m: kind = "a-pair"
                    elif x == m+1 or y == m+1: kind = "b-pair"
                    else:
                        ix = (Ia >> x) & 1; iy = (Ia >> y) & 1
                        kind = "R-pair:inside-U" if (not ix and not iy) else \
                               ("R-pair:inside-I" if (ix and iy) else "R-pair:straddle")
                    f9[kind] += 1
                    if len(f9_ex) < 6: f9_ex.append([m, list(R), Ia, kind, str(v)])
    # F12: the series sub-case  I_a below every element of U  => interior pair
    f12 = dict(checked=0, interior_free=0, wit=[])
    for m in range(2, mmax + 1):
        for R in lv[m]:
            full = (1 << m) - 1
            for Ia in downsets(R, m):
                U = full & ~Ia
                if bin(U).count("1") < 2: continue
                below = all((R[y] & Ia) == Ia for y in range(m) if (U >> y) & 1)
                if not below: continue
                f12["checked"] += 1
                Q = tuple(R) + (Ia, full)
                if not faces(Q, m + 2)["interior"]:
                    f12["interior_free"] += 1
                    if len(f12["wit"]) < 5: f12["wit"].append([m, list(R), Ia])
    out = dict(F9={k: v for k, v in f9.items()}, F9_examples=f9_ex,
               F10={**{k: v for k, v in f10.items() if k != "max_pab_all_ext"},
                    "max_pab_all_ext": str(f10["max_pab_all_ext"])},
               F11={f"|U|={k}": v for k, v in sorted(f11.items())},
               F12=f12)
    D.save("deskL_faces3.json", out)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main(6)

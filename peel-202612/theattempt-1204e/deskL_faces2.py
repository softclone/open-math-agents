#!/usr/bin/env python3
"""deskL_faces2.py -- mechanism table + K-SLOT face (GP841).

F6  mechanism table: over all triples (R, I_a, I_b) with A=empty (I_a subset I_b)
    and |R| <= mmax, group by (|U|, U-is-top) and report count, #interior-free,
    min #interior pairs.
F7  K-SLOT face at n<=9: over all |Max|=2 posets and BOTH orientations, count the
    nested cases (I_b subset I_a) and check p(a,b) <= 1/2, equality iff I_a=I_b.
F8  U=empty face: the two-slot formula collapses to 1/(B+1) <= 1/2 (verified).
"""
import sys, json
from fractions import Fraction
from collections import defaultdict, Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import maximal, downset, prob_matrix, faces, interior_free
from deskL_verify import downsets

def F6(mmax=6):
    lv = D.levels(mmax)
    stat = defaultdict(lambda: dict(n=0, ifree=0, min_int=10**9, pab2_3=0))
    for m in range(1, mmax+1):
        for R in lv[m]:
            full = (1 << m) - 1
            topmask = 0
            for z in range(m):
                if R[z] == full & ~(1 << z): topmask = 1 << z
            ds = downsets(R, m)
            for Ia in ds:
                for Ib in ds:
                    if Ia & ~Ib: continue          # A = empty
                    if Ib != full: continue        # I_b = R
                    Q = tuple(R) + (Ia, Ib)
                    n = m + 2
                    f = faces(Q, n)
                    U = full & ~Ia
                    key = (bin(U).count("1"), (U == topmask) and topmask != 0)
                    s = stat[key]
                    s["n"] += 1
                    k = len(f["interior"])
                    if k == 0: s["ifree"] += 1
                    if k < s["min_int"]: s["min_int"] = k
                    tot, p = prob_matrix(Q, n)
                    if p[m][m+1] == Fraction(2, 3): s["pab2_3"] += 1
    return {f"|U|={k[0]},Utop={k[1]}": v for k, v in sorted(stat.items())}

def F7(nmax=9):
    lv = D.levels(nmax)
    nested = 0; viol = 0; eq = 0; eq_viol = 0; p_gt = 0
    for n in range(2, nmax+1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            tot, p = prob_matrix(P, n)
            for (a, b) in (mx, (mx[1], mx[0])):
                Ia, Ib = downset(P, a), downset(P, b)
                if Ib <= Ia:
                    nested += 1
                    if p[a][b] > Fraction(1, 2): viol += 1
                    if p[a][b] == Fraction(1, 2):
                        eq += 1
                        if Ia != Ib: eq_viol += 1
                if p[a][b] > Fraction(1, 2): p_gt += 1
    return dict(nested=nested, viol=viol, eq_cases=eq, eq_viol=eq_viol,
                p_gt_half_orients=p_gt)

def F8():
    """the U=empty branch: A = 1 in every tau => ratio 1/(B+1) <= 1/2"""
    lv = D.levels(6)
    checked = 0; bad = 0
    for m in range(1, 7):
        for R in lv[m]:
            full = (1 << m) - 1
            Q = tuple(R) + (full, full)
            tot, p = prob_matrix(Q, m+2)
            checked += 1
            if p[m][m+1] > Fraction(1, 2): bad += 1
    return dict(checked=checked, bad=bad)

if __name__ == "__main__":
    out = {}
    out["F6"] = F6(6); print("F6 mechanism table:", json.dumps(out["F6"], indent=0), flush=True)
    out["F7"] = F7(9); print("F7", out["F7"], flush=True)
    out["F8"] = F8(); print("F8", out["F8"], flush=True)
    D.save("deskL_faces2.json", out)

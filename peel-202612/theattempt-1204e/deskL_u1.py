#!/usr/bin/env python3
"""deskL_u1.py -- Theorem L-U1 face (GP841).

Setting: Q has Max(Q)={a,b}, R=Q-{a,b}, I_a subset I_b = R (A = empty), and
U = R - I_a is a single element y.  Claim (proved in the desk):

    p(a,b) = (1+q)/(2+q),      q = Pr[ y is last in a uniform LE of R ].

Consequence: p(a,b) >= 2/3  <=>  q = 1  <=>  y is the greatest element of R.

This rig checks the identity exactly on every |Max|=2 poset n<=9 with
A = empty and |U| = 1, using q = e(R-y)/e(R) (valid because y is maximal in R).
"""
import sys, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import maximal, downset, prob_matrix, faces, restrict

def main(nmax=9):
    lv = D.levels(nmax)
    checked = 0; bad = 0; wit = []
    q_hist = []
    ge23 = 0; ge23_q1 = 0
    for n in range(3, nmax+1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            tot, p = prob_matrix(P, n)
            for (a, b) in (mx, (mx[1], mx[0])):
                Ia, Ib = downset(P, a), downset(P, b)
                R = set(range(n)) - {a, b}
                if Ia - Ib: continue
                if Ib != R: continue
                U = R - Ia
                if len(U) != 1: continue
                y = U.pop()
                keep = sorted(R)
                Rr = restrict(P, keep)
                m = len(keep)
                pos = {v: i for i, v in enumerate(keep)}
                eR = faces(Rr, m)["total"]
                yloc = pos[y]
                Rminus = restrict(Rr, [i for i in range(m) if i != yloc])
                eRm = faces(Rminus, m - 1)["total"]
                q = Fraction(eRm, eR)
                pred = (1 + q) / (2 + q)
                checked += 1
                q_hist.append((q, p[a][b] >= Fraction(2, 3)))
                if p[a][b] != pred:
                    bad += 1
                    if len(wit) < 5:
                        wit.append((n, list(P), a, b, str(p[a][b]), str(pred), str(q)))
                if p[a][b] >= Fraction(2, 3):
                    ge23 += 1
                    if q == 1: ge23_q1 += 1
    return dict(checked=checked, bad=bad, witness=wit,
                p_ge_2_3=ge23, p_ge_2_3_with_q_1=ge23_q1,
                q_values=sorted({str(q) for q, _ in q_hist})[:20],
                n_q_1=sum(1 for q, _ in q_hist if q == 1),
                n_q_lt_1=sum(1 for q, _ in q_hist if q < 1))

if __name__ == "__main__":
    r = main(9)
    print(json.dumps(r, indent=1))
    D.save("deskL_u1.json", r)

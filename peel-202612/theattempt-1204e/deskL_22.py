#!/usr/bin/env python3
"""deskL_22.py -- hunt for universal constraints on the 2+2 configuration
{alpha<a, beta<b} with a,b maximal (GP841).

For each such config in the full census n<=nmax compute
   X = p(alpha,beta), Y = p(a,b), U = p(alpha,b), V = p(a,beta)
and test candidate identities / inequalities.
Also record how often the config sits inside an interior-free poset.
"""
import sys, json
from fractions import Fraction
from collections import Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import maximal, downset, prob_matrix, comparables, faces, interior_free

CANDS = {
    "X+Y-U-V":     lambda X, Y, U, V: X + Y - U - V,
    "X*Y-U*V":     lambda X, Y, U, V: X * Y - U * V,
    "Y-V-(U-X)":   lambda X, Y, U, V: (Y - V) - (U - X),
    "X+V-Y-U":     lambda X, Y, U, V: X + V - Y - U,
}

def main(nmax=8):
    lv = D.levels(nmax)
    cnt = 0
    vals = {k: dict(pos=0, neg=0, zero=0, ex=[]) for k in CANDS}
    extreme_cases = 0
    ifree_cases = 0
    all_extreme = 0
    for n in range(4, nmax + 1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            a, b = mx
            tot, p = prob_matrix(P, n)
            if interior_free(P, n): ifree_cases += 1
            for al in downset(P, a):
                if comparables(P, al, b): continue
                for be in downset(P, b):
                    if comparables(P, be, a): continue
                    if comparables(P, al, be): continue
                    cnt += 1
                    X = p[al][be]; Y = p[a][b]; U = p[al][b]; V = p[a][be]
                    for k, f in CANDS.items():
                        r = f(X, Y, U, V)
                        d = vals[k]
                        if r > 0: d["pos"] += 1
                        elif r < 0:
                            d["neg"] += 1
                            if len(d["ex"]) < 3:
                                d["ex"].append([n, list(P), al, be, str(X), str(Y), str(U), str(V)])
                        else: d["zero"] += 1
                    # all-extreme (all four pairs extreme in Q)?
                    def ext(x, y):
                        return not (Fraction(1,3) < p[x][y] < Fraction(2,3))
                    if ext(al, be) and ext(a, b) and ext(al, b) and ext(a, be):
                        all_extreme += 1
    out = dict(configs=cnt, ifree_posets=ifree_cases, all_extreme=all_extreme,
               candidates={k: {kk: vv for kk, vv in v.items()} for k, v in vals.items()})
    D.save("deskL_22.json", out)
    print("configs", cnt, "ifree posets", ifree_cases, "all-extreme", all_extreme)
    for k, v in vals.items():
        print(k, "pos", v["pos"], "neg", v["neg"], "zero", v["zero"])
        for e in v["ex"]:
            print("   ex", e)

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)

#!/usr/bin/env python3
"""deskL_faces.py -- extra faces for the K-2PT desk (GP841).

F1  block decomposition of the 18 cells:  Q == I_a (+) B3 on {a,b,u}
    (all x in I_a below all of {a,b,u}; u< b; u || a; a || b).
F2  U = empty is impossible: scan all |Max|=2 posets n<=9 -> none has
    I_a = R (a above all of R) among interior-free ones; and p(a,b) <= 1/2
    in every such poset (the two-slot formula gives ratio 1/(B+1) <= 1/2).
F3  p(a,b)=2/3 vs structure: among triples with A=empty, is p(a,b)=2/3
    equivalent to U={top}?  (data, not assumed)
F4  sharpness witness for U=1 but not the top: an explicit poset with
    |U|=1, U not the top of R, and few interior pairs; plus the exact
    interior pair.
F5  the 18 cells: good/bad deletion census (Q-a good, Q-b bad).
"""
import sys, json
from fractions import Fraction
from collections import Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import (maximal, downset, prob_matrix, comparables, faces,
                       interior_free, restrict, is_chain)
from deskL_verify import downsets

def cells(lv, nmax=9):
    out = []
    for n in range(2, nmax+1):
        for P in lv[n]:
            if len(maximal(P, n)) != 2: continue
            if not interior_free(P, n): continue
            out.append((n, tuple(P)))
    return out

def F1(lv, nmax=9):
    bad = 0; rows = []
    for n, P in cells(lv, nmax):
        mx = maximal(P, n)
        tot, p = prob_matrix(P, n)
        a, b = (mx[0], mx[1]) if p[mx[0]][mx[1]] >= p[mx[1]][mx[0]] else (mx[1], mx[0])
        Ia = downset(P, a)
        R = set(range(n)) - {a, b}
        U = R - Ia
        assert len(U) == 1, (n, P, U)
        u = U.pop()
        ok = (Ia | {u} == R) and all((P[y] >> x) & 1 for x in Ia for y in (a, b, u))
        ok = ok and ((P[b] >> u) & 1) and not comparables(P, u, a) and not comparables(P, a, b)
        # B3 check on {a,b,u}: u<b, u||a, a||b, and Max = {a,b}
        ok = ok and maximal(P, n) == sorted([a, b])
        if not ok: bad += 1
        rows.append(dict(n=n, P=list(P), a=a, b=b, u=u, ok=ok, pab=str(p[a][b])))
    return dict(cells=len(rows), bad=bad, rows=rows)

def F2(lv, nmax=9):
    empty_U = 0; empty_U_ifree = 0; maxp = Fraction(0)
    for n in range(2, nmax+1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            tot, p = prob_matrix(P, n)
            a, b = (mx[0], mx[1]) if p[mx[0]][mx[1]] >= p[mx[1]][mx[0]] else (mx[1], mx[0])
            Ia = downset(P, a)
            R = set(range(n)) - {a, b}
            if R - Ia:
                continue
            empty_U += 1
            if p[a][b] > maxp: maxp = p[a][b]
            if interior_free(P, n): empty_U_ifree += 1
    return dict(empty_U_posets=empty_U, empty_U_interior_free=empty_U_ifree,
                max_p_ab=str(maxp))

def F3(lv, nmax=9):
    """among triples with A=empty: p(a,b)=2/3 vs U={top}"""
    agree = 0; disagree = []
    for n in range(3, nmax+1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            tot, p = prob_matrix(P, n)
            for (x, y) in (mx, (mx[1], mx[0])):
                a, b = x, y
                Ia, Ib = downset(P, a), downset(P, b)
                R = set(range(n)) - {a, b}
                if Ia - Ib: continue
                if Ib != R: continue
                keep = sorted(R)
                Rr = restrict(P, keep)
                m = len(keep); full = (1 << m) - 1
                pos = {v: i for i, v in enumerate(keep)}
                IaR = {pos[v] for v in Ia}
                UR = full & ~sum(1 << i for i in IaR) if IaR else full
                topmask = 0
                for z in range(m):
                    if Rr[z] == full & ~(1 << z): topmask = 1 << z
                struct = (UR == topmask) and topmask != 0
                val = (p[a][b] == Fraction(2, 3))
                if struct == val: agree += 1
                else:
                    if len(disagree) < 6:
                        disagree.append(dict(n=n, P=list(P), a=a, b=b,
                                             pab=str(p[a][b]), U=bin(UR),
                                             topmask=bin(topmask), struct=struct))
    return dict(agree=agree, disagree=len(disagree), witness=disagree)

def F4(lv, nmax=9):
    """witnesses: |U|=1, U not the top of R"""
    wit = []
    for n in range(4, nmax+1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            tot, p = prob_matrix(P, n)
            if p[mx[0]][mx[1]] == Fraction(1, 2): continue
            a, b = (mx[0], mx[1]) if p[mx[0]][mx[1]] > p[mx[1]][mx[0]] else (mx[1], mx[0])
            Ia, Ib = downset(P, a), downset(P, b)
            R = set(range(n)) - {a, b}
            keep = sorted(R)
            pos = {v: i for i, v in enumerate(keep)}
            m = len(keep); full = (1 << m) - 1
            IaR = sum(1 << pos[v] for v in Ia)
            UR = full & ~IaR
            if bin(UR).count("1") != 1: continue
            topmask = 0
            for z in range(m):
                if restrict(P, keep)[z] == full & ~(1 << z): topmask = 1 << z
            if UR == topmask: continue
            k = len(faces(P, n)["interior"])
            if len(wit) < 5:
                wit.append(dict(n=n, P=list(P), a=a, b=b, pab=str(p[a][b]),
                                U=bin(UR), topmask=bin(topmask), n_int=k,
                                ints=[[x, y, str(v)] for x, y, v in faces(P, n)["interior"]][:4]))
            if len(wit) >= 5: break
        if len(wit) >= 5: break
    return dict(witness=wit)

def F5(lv, nmax=9):
    c = Counter()
    for n, P in cells(lv, nmax):
        mx = maximal(P, n)
        tot, p = prob_matrix(P, n)
        a, b = (mx[0], mx[1]) if p[mx[0]][mx[1]] >= p[mx[1]][mx[0]] else (mx[1], mx[0])
        ga = is_chain(D.delete(P, n, a), n-1) or interior_free(D.delete(P, n, a), n-1)
        gb = is_chain(D.delete(P, n, b), n-1) or interior_free(D.delete(P, n, b), n-1)
        c[(ga, gb)] += 1
    return {f"Qa_good={k[0]},Qb_good={k[1]}": v for k, v in c.items()}

def main():
    lv = D.levels(9)
    out = {}
    out["F1"] = F1(lv); print("F1 cells/bad:", out["F1"]["cells"], out["F1"]["bad"], flush=True)
    out["F2"] = F2(lv); print("F2", out["F2"], flush=True)
    out["F3"] = F3(lv); print("F3", out["F3"], flush=True)
    out["F4"] = F4(lv); print("F4", out["F4"], flush=True)
    out["F5"] = F5(lv); print("F5", out["F5"], flush=True)
    D.save("deskL_faces.json", out)

if __name__ == "__main__":
    main()

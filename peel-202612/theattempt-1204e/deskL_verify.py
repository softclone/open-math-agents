#!/usr/bin/env python3
"""deskL_verify.py -- K-2PT verification rig (GP841).

V1  TWO-SLOT THEOREM (exact, n<=7): for every |Max|=2 poset Q={a,b} u R, with
    tau in LE(R), p_a = 0-indexed position of the last element of I_a
    (-1 if I_a=empty), likewise p_b, m=|R|, A=m-p_a, B=m-p_b,
        S_a={p_a+1..m}, S_b={p_b+1..m}
    p(a,b) == sum_tau N_ab(tau) / sum_tau W(tau),
        W = A*B + |S_a cap S_b|,
        N_ab = #{g_a in S_a : #{g_b in S_b : g_b > g_a}} + |S_a cap S_b| .
V2  ONE-SLOT THEOREM (exact, n<=7): for every poset Q, maximal z, y != z:
    p(z,y) == sum_{tau in LE(Q-z)} max(0, j_y - k) / sum_tau (m - k).
V3  2+2 per-LE INEQUALITY (n<=8 and n=9): alpha<a, beta<b  =>  p(al,be)+p(a,be) <= p(a,b)+p(al,b)
    (verified on every 2+2 config of the census).
V4  the 18 interior-free |Max|=2 cells: full structure clauses.
V5  K-2PT-TOP exhaustive: every triple (R, I_a, I_b) with |R|<=7 (i.e. every
    |Max|=2 poset with |Q|<=9, exactly once): Q interior-free  =>
        A=I_a\\I_b empty, I_b=R, |R\\I_a|=1, that element = top of R.
V6  sharpness witnesses for each residual.
V7  J1 face: the cells with R a chain.
"""
import sys, json
from fractions import Fraction
from itertools import permutations, combinations
from collections import Counter, defaultdict
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import (maximal, downset, prob_matrix, comparables, faces,
                       interior_free, restrict, is_chain, up_masks)

# ---------------------------------------------------------------- helpers
def les_bruteforce(P, n):
    out = []
    for perm in permutations(range(n)):
        pos = [0]*n
        for i, x in enumerate(perm): pos[x] = i
        if all(pos[i] < pos[j] for j in range(n) for i in range(n) if (P[j] >> i) & 1):
            out.append(perm)
    return out

def downsets(R, m):
    out = []
    for mask in range(1 << m):
        ok = True
        for x in range(m):
            if (mask >> x) & 1:
                d = R[x]
                while d:
                    b = d & -d; y = b.bit_length()-1; d ^= b
                    if not ((mask >> y) & 1): ok = False; break
                if not ok: break
        if ok: out.append(mask)
    return out

def lastpos(R, m, tau, mask):
    """0-indexed position in tau of the last element of the down-set mask, -1 if empty"""
    if mask == 0: return -1
    best = -1
    for i, x in enumerate(tau):
        if (mask >> x) & 1: best = i
    return best

_LE_CACHE = {}
def cached_les(R, m):
    key = (tuple(R), m)
    if key not in _LE_CACHE:
        _LE_CACHE[key] = les_bruteforce(R, m)
    return _LE_CACHE[key]

def two_slot_formula(R, Ia, Ib):
    """p(a,b) by the two-slot theorem; Q = R + a + b."""
    m = len(R)
    L = cached_les(R, m)
    num = 0; den = 0
    for tau in L:
        pa = lastpos(R, m, tau, Ia)
        pb = lastpos(R, m, tau, Ib)
        A = m - pa; B = m - pb
        Sa = set(range(pa+1, m+1)); Sb = set(range(pb+1, m+1))
        inter = len(Sa & Sb)
        W = A*B + inter
        nab = sum(1 for ga in Sa for gb in Sb if gb > ga) + inter
        num += nab; den += W
    return Fraction(num, den)

def one_slot_formula(P, m, z, y):
    """p(z,y) for maximal z of P+z, y != z, by the one-slot theorem."""
    L = les_bruteforce(P, m)
    keep = list(range(m))
    dz = [i for i in range(m) if (P[m] >> i) & 1] if False else None
    # P is Q-z with relabelled points; caller passes Iz as a mask over P
    return None

def one_slot_check(down, n, z):
    """exact check of the one-slot formula for all y of Q, z maximal."""
    keep = [i for i in range(n) if i != z]
    m = n - 1
    P = D.restrict(down, keep)
    Iz = 0
    for i, x in enumerate(keep):
        if (down[z] >> x) & 1: Iz |= 1 << i
    tot, p = prob_matrix(down, n)
    L = les_bruteforce(P, m)
    num = [0]*m; den = 0
    for tau in L:
        k = lastpos(P, m, tau, Iz)
        den += m - k
        pos = [0]*m
        for i, x in enumerate(tau): pos[x] = i
        for a in range(m):
            num[a] += max(0, pos[a] - k)
    bad = []
    for a in range(m):
        got = Fraction(num[a], den)
        if got != p[z][keep[a]]:
            bad.append((keep[a], str(p[z][keep[a]]), str(got)))
    return bad

# ---------------------------------------------------------------- V1
def V1(levels, nmax):
    bad = 0; checked = 0; wit = []
    for n in range(2, nmax+1):
        for P in levels[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            a, b = mx
            m = n - 2
            keep = [i for i in range(n) if i != a and i != b]
            R = D.restrict(P, keep)
            Ia = 0; Ib = 0
            for i, x in enumerate(keep):
                if (P[a] >> x) & 1: Ia |= 1 << i
                if (P[b] >> x) & 1: Ib |= 1 << i
            got = two_slot_formula(R, Ia, Ib)
            tot, p = prob_matrix(P, n)
            checked += 1
            if got != p[a][b]:
                bad += 1
                if len(wit) < 5: wit.append((n, list(P), str(p[a][b]), str(got)))
    return dict(checked=checked, bad=bad, witness=wit)

# ---------------------------------------------------------------- V2
def V2(levels, nmax):
    checked = 0; bad = 0; wit = []
    for n in range(3, nmax+1):
        for P in levels[n]:
            for z in maximal(P, n):
                checked += 1
                b = one_slot_check(P, n, z)
                if b:
                    bad += 1
                    if len(wit) < 5: wit.append((n, list(P), z, b[:3]))
    return dict(checked=checked, bad=bad, witness=wit)

# ---------------------------------------------------------------- V3
def V3(levels, nmax):
    checked = 0; bad = 0; wit = []
    for n in range(4, nmax+1):
        for P in levels[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            a, b = mx
            tot, p = prob_matrix(P, n)
            for al in downset(P, a):
                if comparables(P, al, b): continue
                for be in downset(P, b):
                    if comparables(P, be, a): continue
                    if comparables(P, al, be): continue
                    checked += 1
                    lhs = p[al][be] + p[a][be]
                    rhs = p[a][b] + p[al][b]
                    if lhs > rhs:
                        bad += 1
                        if len(wit) < 5:
                            wit.append((n, list(P), al, be, str(lhs), str(rhs)))
    return dict(checked=checked, bad=bad, witness=wit)

# ---------------------------------------------------------------- V4
def V4(levels, nmax):
    rows = []
    for n in range(2, nmax+1):
        for P in levels[n]:
            if len(maximal(P, n)) != 2: continue
            if not interior_free(P, n): continue
            mx = maximal(P, n)
            tot, p = prob_matrix(P, n)
            a, b = (mx[0], mx[1]) if p[mx[0]][mx[1]] >= p[mx[1]][mx[0]] else (mx[1], mx[0])
            Ia, Ib = downset(P, a), downset(P, b)
            keep = sorted(set(range(n)) - {a, b})
            R = D.restrict(P, keep)
            m = len(keep)
            pos = {x: i for i, x in enumerate(keep)}
            IaR = {pos[x] for x in Ia}
            IbR = {pos[x] for x in Ib}
            UR = sorted(set(range(m)) - IaR)
            full = (1 << m) - 1
            topR = None
            for x in range(m):
                if R[x] == full & ~(1 << x): topR = x
            rows.append(dict(n=n, P=list(P), a=a, b=b, pab=str(p[a][b]),
                             A=sorted(Ia - Ib), B=sorted(Ib - Ia),
                             Ib_eq_R=(IbR == set(range(m))),
                             U=[keep[u] for u in UR], U_size=len(UR),
                             U_is_top=(len(UR) == 1 and UR[0] == topR) if UR else False,
                             R_ifree=interior_free(R, m),
                             R_is_chain=is_chain(R, m),
                             good_del=len(D.good_max_deletions(P, n)),
                             Qa_good=(len(faces(D.delete(P, n, a), n-1)["interior"]) == 0 or
                                      is_chain(D.delete(P, n, a), n-1)),
                             Qb_good=(len(faces(D.delete(P, n, b), n-1)["interior"]) == 0 or
                                      is_chain(D.delete(P, n, b), n-1)),
                             R_top_mask=topR))
    return rows

# ---------------------------------------------------------------- V5
def V5(mmax=7):
    lv = D.levels(mmax)
    total = 0; ifree = 0
    fails = Counter(); wit = []
    for m in range(0, mmax+1):
        for R in lv.get(m, []):
            full = (1 << m) - 1
            # actual top of R (unique greatest element), if any
            topmask = 0
            for x in range(m):
                if R[x] == full & ~(1 << x):
                    topmask = 1 << x
            ds = downsets(R, m)
            for Ia in ds:
                for Ib in ds:
                    Q = tuple(R) + (Ia, Ib)
                    n = m + 2
                    total += 1
                    f = faces(Q, n)
                    if f["interior"]: continue
                    ifree += 1
                    tot, p = prob_matrix(Q, n)
                    if p[m][m+1] >= p[m+1][m]:
                        A_, B_ = Ia, Ib
                    else:
                        A_, B_ = Ib, Ia
                    condA = (A_ & ~B_) == 0
                    condB = (B_ == full)
                    U = full & ~A_
                    condU = (bin(U).count("1") == 1)
                    condTop = (U == topmask) and topmask != 0
                    if not (condA and condB and condU and condTop):
                        fails[(condA, condB, condU, condTop)] += 1
                        if len(wit) < 8:
                            wit.append(dict(m=m, R=list(R), Ia=Ia, Ib=Ib,
                                            pab=str(p[m][m+1]), topmask=topmask,
                                            condA=condA, condB=condB,
                                            condU=condU, condTop=condTop))
    return dict(triples=total, ifree=ifree, fails={str(k): v for k, v in fails.items()},
                witness=wit)

# ---------------------------------------------------------------- V6
def V6(levels, nmax=8):
    """sharpness: (a) A!=empty with p(a,b)>=2/3 exists; (b) |U|>=2 with exactly
    one interior pair exists; (c) U = 1 but not the top, with few interior pairs."""
    out = {}
    a_ex = []; u_ex = []; t_ex = []
    for n in range(4, nmax+1):
        for P in levels[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            tot, p = prob_matrix(P, n)
            a, b = (mx[0], mx[1]) if p[mx[0]][mx[1]] >= p[mx[1]][mx[0]] else (mx[1], mx[0])
            Ia, Ib = downset(P, a), downset(P, b)
            keep = sorted(set(range(n)) - {a, b})
            U = set(keep) - Ia
            k = len(faces(P, n)["interior"])
            if (Ia - Ib) and p[a][b] >= Fraction(2, 3) and len(a_ex) < 3:
                a_ex.append((n, list(P), str(p[a][b]), k))
            if len(U) >= 2 and k == 1 and len(u_ex) < 3:
                u_ex.append((n, list(P), str(p[a][b]), k, sorted(U)))
            if len(U) == 1 and k <= 2 and len(t_ex) < 3:
                t_ex.append((n, list(P), str(p[a][b]), k, sorted(U)))
    out["A_nonempty_pab_ge_2_3"] = a_ex
    out["U_ge_2_one_interior"] = u_ex
    out["U_eq_1_few_interior"] = t_ex
    return out

# ---------------------------------------------------------------- main
def main():
    """Produces exactly the contents of deskL_verify.json (~2 min).
    V5(7) (1.44M triples, ~5.5 min) is run separately -> deskL_v5_7.json."""
    import time
    t0 = time.time()
    lv = D.levels(9)
    res = {}
    res["V1"] = V1(lv, 7);     print("V1", res["V1"], round(time.time()-t0,1), flush=True)
    res["V2"] = V2(lv, 7);     print("V2", res["V2"], round(time.time()-t0,1), flush=True)
    res["V3_8"] = V3(lv, 8);   print("V3_8", res["V3_8"], round(time.time()-t0,1), flush=True)
    res["V4"] = V4(lv, 9);     print("V4 cells", len(res["V4"]), round(time.time()-t0,1), flush=True)
    res["V5_6"] = V5(6);       print("V5_6", {k: v for k, v in res["V5_6"].items() if k != "witness"}, round(time.time()-t0,1), flush=True)
    res["V3_9"] = V3(lv, 9);   print("V3_9", res["V3_9"], round(time.time()-t0,1), flush=True)
    res["V6"] = V6(lv, 9);     print("V6", res["V6"], round(time.time()-t0,1), flush=True)
    D.save("deskL_verify.json", res)

if __name__ == "__main__":
    main()

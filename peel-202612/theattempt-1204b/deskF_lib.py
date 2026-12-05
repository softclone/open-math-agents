#!/usr/bin/env python3
"""deskF_lib.py -- forward-attack library (deskF, 2026-12-04).

New structural engine: the PROBABILITY TOTAL ORDER (Theorem F1).
For an interior-free poset P (no pair with 1/3 < p < 2/3), the relation
    x -> y  iff  x <_P y  or  (x || y and p(x,y) >= 2/3)
is a TOTAL ORDER extending <_P (a canonical linear extension).  This module
builds that order, checks it, and provides the faces for the new lemmas:
  F1   : -> is a total order / linear extension (interior-free P).
  F1.2 : Aut(P)=1 for interior-free P (short proof via F1).
  F-q  : minimal-element first-probability bounds (general + interior-free).
  F-AP : B3 cross-probabilities form an increasing arithmetic progression.
All numbers computed in-code (GP841).  Reuses shop ideal_dp + desk1_lib.
"""
import sys
from fractions import Fraction
from itertools import permutations
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import ideal_dp as ID
import desk1_lib as L   # constructors, faces_from_cnt, dp_faces, recognize_blocks

if len(ID.BITS_CACHE) < (1 << 12):
    ID.BITS_CACHE = [tuple(i for i in range(m.bit_length()) if (m >> i) & 1)
                     for m in range(1 << 12)]


def prob_matrix(down, n):
    """total e(P) and p[x][y] = Pr[x before y] as exact Fractions (x != y)."""
    f = ID.ideal_face2(down, n)
    total = f["total"]
    cnt = f["cnt"]
    p = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for x in range(n):
        for y in range(n):
            if x != y:
                p[x][y] = Fraction(cnt[x * n + y], total)
    return total, p


def comparable(down, n):
    """lt[x][y] = True iff x <_P y (strict)."""
    lt = [[False] * n for _ in range(n)]
    for y in range(n):
        d = down[y]
        while d:
            b = d & -d
            x = b.bit_length() - 1
            d ^= b
            lt[x][y] = True
    return lt


def build_prec(down, n, p):
    """The probability relation -> : x->y iff x<_P y or (x||y and p[x][y]>=2/3).
    Returns prec[x][y] bool.  For interior-free P this is a total order (F1)."""
    lt = comparable(down, n)
    prec = [[False] * n for _ in range(n)]
    for x in range(n):
        for y in range(n):
            if x == y:
                continue
            if lt[x][y]:
                prec[x][y] = True
            elif not lt[y][x]:
                # incomparable: orient by the 2/3-bias
                if p[x][y] >= Fraction(2, 3):
                    prec[x][y] = True
                elif p[y][x] >= Fraction(2, 3):
                    prec[y][x] = True
                # if neither (interior pair present) leave both False
    return prec


def is_total_order(prec, n):
    """irreflexive + complete (exactly one direction per pair) + transitive."""
    for x in range(n):
        if prec[x][x]:
            return False, "reflexive"
    for x in range(n):
        for y in range(x + 1, n):
            if prec[x][y] == prec[y][x]:
                return False, f"incomplete pair {x},{y}"
    for x in range(n):
        for y in range(n):
            if prec[x][y]:
                for z in range(n):
                    if prec[y][z] and not prec[x][z]:
                        return False, f"nontransitive {x}->{y}->{z}"
    return True, "ok"


def is_linear_extension(prec, down, n):
    """prec extends <_P and is a total order."""
    ok, _ = is_total_order(prec, n)
    if not ok:
        return False
    lt = comparable(down, n)
    for x in range(n):
        for y in range(n):
            if lt[x][y] and not prec[x][y]:
                return False
    return True


def order_list(prec, n):
    """If prec is a total order, return the list x_1,...,x_n (bottom->top)."""
    # rank of x = number of y with y -> x
    rank = [sum(1 for y in range(n) if prec[y][x]) for x in range(n)]
    if sorted(rank) != list(range(n)):
        return None
    return [x for _, x in sorted(zip(rank, range(n)))]


def aut_count_brute(down, n):
    """|Aut(P)| by brute force (small n only)."""
    cnt = 0
    for perm in permutations(range(n)):
        ok = True
        for x in range(n):
            for y in range(n):
                if ((down[x] >> y) & 1) != ((down[perm[x]] >> perm[y]) & 1):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            cnt += 1
    return cnt


def minimal_elements(down, n):
    return [x for x in range(n) if down[x] == 0]


def maximal_elements(down, n):
    up = L.up_masks(down, n)
    return [x for x in range(n) if up[x] == 0]


def first_probs(down, n, p=None):
    """q_x = Pr[x is first in a uniform LE], exact.  q_x = (#LE of P-x with x
    minimal forced) ... computed as sum over ideals: x first iff x minimal and
    the remaining LE starts ... easiest: q_x = e(P with x removed as first)/e(P)
    = (#LE where x first)/e(P).  #LE where x first = e(P - x) if x minimal else 0,
    because x first forces x minimal and the rest is any LE of P-x."""
    total, pp = prob_matrix(down, n) if p is None else (None, p)
    if total is None:
        total = ID.ideal_face2(down, n)["total"]
    q = []
    mins = set(minimal_elements(down, n))
    for x in range(n):
        if x not in mins:
            q.append(Fraction(0))
        else:
            sub = L_delete(down, n, x)
            e_sub = ID.ideal_face2(sub, n - 1)["total"] if n > 1 else 1
            q.append(Fraction(e_sub, total))
    return q


def L_delete(down, n, z):
    keep = [i for i in range(n) if i != z]
    idx = {i: k for k, i in enumerate(keep)}
    out = [0] * (n - 1)
    for i in keep:
        m = 0
        d = down[i]
        while d:
            b = d & -d
            j = b.bit_length() - 1
            d ^= b
            if j != z:
                m |= 1 << idx[j]
        out[idx[i]] = m
    return tuple(out)


def faces(down, n):
    return L.dp_faces(down, n)


def interior_free(f):
    return len(f["interior"]) == 0


def has_fair(f):
    return len(f["fair"]) >= 1


# ---- F-AP: arithmetic progression of B3 cross probabilities --------------
def bc_rank_laws(comp):
    """Same as gapx_lib.bc_rank_laws (correct B3 law: p at nu w.p.2/3, nu+1 1/3)."""
    laws = []
    nu = 1
    for bi, b in enumerate(comp):
        if b == 1:
            laws.append((f"B1[{bi}]", {nu: 1}))
            nu += 1
        else:
            laws.append((f"B3[{bi}].p", {nu: 2, nu + 1: 1}))
            laws.append((f"B3[{bi}].q", {nu + 1: 1, nu + 2: 2}))
            laws.append((f"B3[{bi}].r", {nu: 1, nu + 1: 1, nu + 2: 1}))
            nu += 3
    return laws


def cross_prob(lawx, lawy, q, r):
    """Pr[x before y] in Q (+) R given rank laws (units of 1/3), |Q|=q,|R|=r.
    g(i,j) = Pr[#Q in first i+j-1 merged slots >= i] (hypergeometric tail)."""
    from math import comb
    def g(i, j):
        m = i + j - 1
        if m > q + r:
            return Fraction(0)
        num = sum(comb(q, k) * comb(r, m - k)
                  for k in range(i, min(q, m) + 1) if 0 <= m - k <= r)
        return Fraction(num, comb(q + r, m))
    s = Fraction(0)
    for i, wi in lawx.items():
        for j, wj in lawy.items():
            s += Fraction(wi * wj, 9) * g(i, j)
    return s


def check_AP(compQ, compR, biR):
    """For a B3 block biR of R, verify (M[x,p],M[x,r],M[x,q]) is an increasing
    arithmetic progression for every x in Q (Lemma F-AP).  Returns list of
    (name, Mp, Mr, Mq, is_AP)."""
    q = sum(compQ); r = sum(compR)
    lQ = bc_rank_laws(compQ)
    lR = bc_rank_laws(compR)
    # locate the B3 block biR in lR
    idx = 0; target = None
    for bidx, b in enumerate(compR):
        if b == 3 and bidx == biR:
            target = idx
            break
        idx += 1 if b == 1 else 3
    if target is None:
        return None
    lp = lR[target][1]; lq = lR[target + 1][1]; lr = lR[target + 2][1]
    out = []
    for name, lawx in lQ:
        Mp = cross_prob(lawx, lp, q, r)
        Mr = cross_prob(lawx, lr, q, r)
        Mq = cross_prob(lawx, lq, q, r)
        isAP = (Mp - Mr == Mr - Mq) and (Mp < Mr < Mq)
        out.append((name, Mp, Mr, Mq, isAP))
    return out


if __name__ == "__main__":
    # sanity: B3 and a block chain
    for comp in [(3,), (1, 3), (3, 3), (1, 3, 1, 3)]:
        d = L.block_chain(comp)
        n = len(d)
        total, p = prob_matrix(d, n)
        prec = build_prec(d, n, p)
        ok, msg = is_total_order(prec, n)
        le = is_linear_extension(prec, down=d, n=n)
        ol = order_list(prec, n)
        f = faces(d, n)
        print(comp, "n", n, "e", total, "tight", f["tight"],
              "prec_total", ok, "LE", le, "order", ol)

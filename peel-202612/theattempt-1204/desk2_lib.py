#!/usr/bin/env python3
"""Desk2 support-library for the tight-poset theorems (T2/T3/T5).

Everything is computed, nothing retyped (GP841).  Posets are strict-downset
tuples: down[i] = bitmask of elements strictly below i.

Naming (matching the shop rigs):
  total   = e(P) = #linear extensions          (ideal_dp.ideal_face2 "total")
  p(x,y)  = cnt[x*n+y]/total = P(x before y)   (code's pair face)
  fair    = 1/3 <= p <= 2/3
  interior= 1/3 <  p <  2/3
  tight   = >=1 fair pair and no interior pair
"""
import sys, itertools, math
from fractions import Fraction

sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as D
import census_n56 as C

# ideal_dp.BITS_CACHE is sized 256 (n<=8); widen it so ideal_face2 works at n=9..12
D.BITS_CACHE = [tuple(D.bits(m)) for m in range(1 << 12)]


# ---------------------------------------------------------------- basics
def bits(m):
    out = []
    while m:
        b = m & -m
        m ^= b
        out.append(b.bit_length() - 1)
    return out


def up_masks(down, n):
    up = [0] * n
    for i in range(n):
        for j in bits(down[i]):
            up[j] |= 1 << i
    return up


def profile(down, n):
    """(e(P), {(x,y): Fraction}) with x<y in label order."""
    f = D.ideal_face2(down, n)
    tot = f["total"]
    cnt = f["cnt"]
    P = {}
    for x in range(n):
        for y in range(x + 1, n):
            P[(x, y)] = Fraction(cnt[x * n + y], tot)
    return tot, P


def width_of(down, n):
    comp = []
    up = up_masks(down, n)
    for i in range(n):
        comp.append(down[i] | up[i])
    best = 0
    for S in range(1 << n):
        ok = True
        for i in bits(S):
            if comp[i] & S:
                ok = False
                break
        if ok:
            best = max(best, bin(S).count("1"))
    return best


def antichains(down, n):
    """all maximal antichains as masks"""
    comp = [down[i] | up_masks(down, n)[i] for i in range(n)]
    out = []
    for S in range(1, 1 << n):
        if all(not (comp[i] & S) for i in bits(S)):
            out.append(S)
    return out


def has_k_antichain(down, n, k):
    comp = [down[i] | up_masks(down, n)[i] for i in range(n)]
    for S in range(1 << n):
        if bin(S).count("1") != k:
            continue
        if all(not (comp[i] & S) for i in bits(S)):
            return True
    return False


def classify(tot, P):
    fair = [(pr, q) for pr, q in P.items() if Fraction(1, 3) <= q <= Fraction(2, 3)]
    interior = [(pr, q) for pr, q in P.items() if Fraction(1, 3) < q < Fraction(2, 3)]
    boundary = [(pr, q) for pr, q in fair if q in (Fraction(1, 3), Fraction(2, 3))]
    tight = bool(fair) and not interior
    return fair, boundary, interior, tight


# ---------------------------------------------------------------- poset zoo
def ordinal_sum(P, Q):
    a, b = len(P), len(Q)
    fullP = (1 << a) - 1
    nd = list(P) + [0] * b
    for j in range(b):
        nd[a + j] = (Q[j] << a) | fullP
    return tuple(nd)


B1 = (0,)
B3 = (4, 0, 0)          # 2 < 0, element 1 isolated  (chain_2 disjoint-union chain_1)


def block_poset(comp):
    P = ()
    for s in comp:
        P = ordinal_sum(P, B1 if s == 1 else B3)
    return P


def compositions_13(n):
    out = []

    def rec(rem, acc):
        if rem == 0:
            out.append(tuple(acc))
            return
        for s in (1, 3):
            if s <= rem:
                acc.append(s)
                rec(rem - s, acc)
                acc.pop()
    rec(n, [])
    return out


def layer_poset(layers):
    """ordinal sum of antichains with given sizes, bottom->top."""
    P = ()
    for a in layers:
        P = ordinal_sum(P, tuple(0 for _ in range(a)))
    return P


def layers_of_layered(down, n):
    """If P is an ordinal sum of antichains (incomparability transitive),
    return the layer size vector, else None."""
    up = up_masks(down, n)
    inc = [0] * n
    for i in range(n):
        for j in range(n):
            if j != i and not (down[i] >> j) & 1 and not (up[i] >> j) & 1:
                inc[i] |= 1 << j
    for i in range(n):
        for j in bits(inc[i]):
            if inc[j] != inc[i]:
                return None
        if inc[i] != (inc[i] | (1 << i)):
            pass
    seen = 0
    layers = []
    for i in range(n):
        if (seen >> i) & 1:
            continue
        comp = inc[i] | (1 << i)
        layers.append(comp)
        seen |= comp
    # order layers: A below B iff every a in A below every b in B
    def below(A, B):
        a0 = bits(A)[0]
        return all((down[b] & A) == A for b in bits(B))
    k = len(layers)
    for i in range(k):
        for j in range(k):
            if i == j:
                continue
            if below(layers[i], layers[j]):
                continue
            if below(layers[j], layers[i]):
                continue
            return None
    order = sorted(range(k), key=lambda i: sum(1 for j in range(k) if j != i and below(layers[j], layers[i])))
    return tuple(bin(layers[i]).count("1") for i in order)


def fib(n):            # F_1=F_2=1
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return a


def cseq(N):
    c = {0: 1, 1: 1, 2: 1}
    for n in range(3, N + 1):
        c[n] = c[n - 1] + c[n - 3]
    return c

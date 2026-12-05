#!/usr/bin/env python3
"""delib.py -- deletion-structure library (deskH, 2026-12-04).

Block model: tight posets = ordinal sums of B1 (point) and B3 = chain2 + free
point, with >=1 B3 (Theorem A proved; (=>) verified through n=12).  This module
builds block chains, tests tightness with the bit-parallel ideal DP, enumerates
ideals / maximal elements, and performs maximal deletions.

All results computed in-code (GP841).
"""
import sys
from fractions import Fraction
sys.path.insert(0, 'C:/Users/user/shop4/scripts')
sys.path.insert(0, 'C:/Users/user/shop4/data/theattempt-1204')
import ideal_dp as D
from desk3_bitset import ideal_face_bitset2

B1 = (0,)
B3 = (4, 0, 0)          # p<q, r free: down[0]=4 means 2<0 ; peel_structure convention


def bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m ^= b


def ordinal_sum(P, Q):
    a, b = len(P), len(Q)
    full = (1 << a) - 1
    nd = list(P) + [0] * b
    for j in range(b):
        nd[a + j] = (Q[j] << a) | full
    return tuple(nd)


def block_poset(comp):
    P = ()
    for s in comp:
        P = ordinal_sum(P, B1 if s == 1 else B3)
    return P


def compositions(n, parts=(1, 3)):
    out = []
    def rec(rem, acc):
        if rem == 0:
            out.append(tuple(acc)); return
        for s in parts:
            if s <= rem:
                acc.append(s); rec(rem - s, acc); acc.pop()
    rec(n, [])
    return out


def tight_comps(n):
    return [c for c in compositions(n) if 3 in c]


def chains(n):
    return tuple((1 << i) - 1 for i in range(n))


def up_masks(down, n):
    up = [0] * n
    for j in range(n):
        for i in bits(down[j]):
            up[i] |= 1 << j
    return up


def is_total_order(down, n):
    up = up_masks(down, n)
    for x in range(n):
        for y in range(x + 1, n):
            if not ((down[y] >> x) & 1 or (down[x] >> y) & 1):
                return False
    return True


def faces(down, n=None):
    """Return dict(total, fair, boundary, interior) with exact fractions."""
    if n is None:
        n = len(down)
    r = ideal_face_bitset2(down, n)
    total = r['total']; cnt = r['cnt']
    fair = []; boundary = []; interior = []
    for x in range(n):
        for y in range(x + 1, n):
            # use cnt in both directions: cnt[x*n+y] counts x before y
            cxy = cnt[x * n + y]
            if 3 * cxy >= total and 3 * cxy <= 2 * total:
                p = Fraction(cxy, total)
                fair.append((x, y, cxy, p))
                if 3 * cxy == total or 3 * cxy == 2 * total:
                    boundary.append((x, y, cxy, p))
                else:
                    interior.append((x, y, cxy, p))
    return {'total': total, 'fair': fair, 'boundary': boundary,
            'interior': interior, 'cnt': cnt, 'n': n}


def is_tight(down, n=None):
    f = faces(down, n)
    return len(f['fair']) > 0 and len(f['interior']) == 0


def ideal_masks(down, n):
    """All ideals (down-closed masks) of the poset, as a list."""
    out = []
    for S in range(1 << n):
        ok = True
        ss = S
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if down[i] & ~S:
                ok = False; break
        if ok:
            out.append(S)
    return out


def add_maximal(down, n, S):
    """Add new element n above exactly the ideal S (z maximal)."""
    q = list(down) + [S]
    return tuple(q)


def max_elements(down, n):
    up = up_masks(down, n)
    return [i for i in range(n) if up[i] == 0]


def delete_element(down, n, z):
    """Induced subposet on [n]\\{z}, relabeled 0..n-2 preserving order."""
    keep = [i for i in range(n) if i != z]
    idx = {i: k for k, i in enumerate(keep)}
    out = [0] * (n - 1)
    for i in keep:
        m = 0
        for j in bits(down[i]):
            if j != z:
                m |= 1 << idx[j]
        out[idx[i]] = m
    return tuple(out)


def max_deletions(down, n):
    return [(z, delete_element(down, n, z)) for z in max_elements(down, n)]


def block_cut_profile(down, comp):
    """For a block chain with composition comp, return prefix sizes."""
    pref = [0]
    for s in comp:
        pref.append(pref[-1] + s)
    return pref


def is_block_cut_mask(S, comp):
    """Is the ideal mask S a union of complete blocks?"""
    pref = block_cut_profile(None, comp)
    cuts = set(pref)
    n = pref[-1]
    # mask of the first k elements in block order: blocks are contiguous in
    # block_poset labeling (block_poset stacks blocks in order)
    for k in range(n + 1):
        if S == (1 << k) - 1:
            return k in cuts, k
    return False, S.bit_count()


if __name__ == '__main__':
    # sanity faces
    print('B3 tight:', is_tight(B3, 3), 'V tight:', is_tight((0, 1, 1), 3))
    P = ordinal_sum(B1, B3)
    print('B1+B3 tight:', is_tight(P, 4), 'B3+B2 tight:', is_tight(ordinal_sum(B3, (0, 1)), 5))
    for n in range(3, 13):
        tc = tight_comps(n)
        print(n, 'tight comps', len(tc))

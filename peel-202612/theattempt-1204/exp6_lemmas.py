#!/usr/bin/env python3
"""Experiment 6 (T3): machine-check the lemmas used in desk2-T3-*.md

L1  automorphism with a 2-cycle at (x,sx)  =>  p(x,sx) = 1/2
L2  full support: every linear order of a 3-antichain is induced by some extension
L3  strict inequality   1 < p(a,b)+p(b,c)+p(c,a) < 2   for every 3-antichain
L4  nontrivial Aut => an interior pair  (hence tight => |Aut| = 1)
L4b automorphism of order 3, orbit {x,sx,s2x}: q = p(x,sx) is strictly interior
L5  all pairs extreme => every 3-antichain has a dominant order (all three p >= 2/3)
"""
import sys, itertools
from fractions import Fraction
from collections import Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L
import peel_explore as PE
import peel_memo as PM


def acyclic_add(down, n, extra):
    """is P + extra (list of (i,j): i<j) acyclic?  reachability closure."""
    reach = [down[j] for j in range(n)]
    for (i, j) in extra:
        reach[j] |= 1 << i
    changed = True
    while changed:
        changed = False
        for k in range(n):
            for j in range(n):
                if (reach[j] >> k) & 1:
                    new = reach[j] | reach[k]
                    if new != reach[j]:
                        reach[j] = new
                        changed = True
    return all(not ((reach[i] >> i) & 1) for i in range(n))


def three_antichains(down, n):
    up = L.up_masks(down, n)
    out = []
    for A in range(1 << n):
        if bin(A).count("1") != 3:
            continue
        els = L.bits(A)
        if any((down[b] >> a) & 1 or (up[b] >> a) & 1
               for a, b in itertools.combinations(els, 2)):
            continue
        out.append(els)
    return out


def pr(P, x, y):
    return P[(min(x, y), max(x, y))] if x < y else 1 - P[(min(x, y), max(x, y))]


def main():
    # ---------- L2 (brute force, n=5) / L3 (all antichains, n=5,6)
    for n in (5, 6):
        cnt_anti = 0
        bad_support = 0
        bad_strict = 0
        for down in L.C.gen_posets(n):
            tot, P = L.profile(down, n)
            for els in three_antichains(down, n):
                cnt_anti += 1
                a, b, c = els
                s = pr(P, a, b) + pr(P, b, c) + pr(P, c, a)
                if not (1 < s < 2):
                    bad_strict += 1
                if n == 5:
                    seen = set()
                    for perm in itertools.permutations(range(n)):
                        pos = [0] * n
                        for k, e in enumerate(perm):
                            pos[e] = k
                        if any(pos[j] < pos[i] for j in range(n) for i in L.bits(down[j])):
                            continue
                        seen.add(tuple(sorted(els, key=lambda e: pos[e])))
                    if len(seen) != 6:
                        bad_support += 1
        print(f"[L2/L3 n={n}] 3-antichains checked={cnt_anti} "
              f"support<6: {bad_support if n==5 else 'n/a'}  strict-inequality failures: {bad_strict}")
    # support at n=6 via acyclicity of P + order (independent of the profile code)
    n = 6
    bad = 0
    chk = 0
    for down in L.C.gen_posets(n):
        for els in three_antichains(down, n):
            for tau in itertools.permutations(els):
                chk += 1
                extra = [(tau[i], tau[i + 1]) for i in range(2)]
                if not acyclic_add(down, n, extra):
                    bad += 1
    print(f"[L2 n={n}] order-embeddings P+tau acyclic: checked={chk} not-acyclic={bad}")

    # ---------- L1 / L4b at n=5, full brute force over automorphisms
    n = 5
    two = three = bad2 = bad3 = 0
    for down in L.C.gen_posets(n):
        tot, P = L.profile(down, n)
        for p in itertools.permutations(range(n)):
            if not all(((down[p[j]] >> p[i]) & 1) == ((down[j] >> i) & 1)
                       for j in range(n) for i in range(n)):
                continue
            if p == tuple(range(n)):
                continue
            for x in range(n):
                if p[x] != x and p[p[x]] == x:            # 2-cycle
                    two += 1
                    if pr(P, x, p[x]) != Fraction(1, 2):
                        bad2 += 1
                if p[x] != x and p[p[p[x]]] == x:         # 3-cycle
                    three += 1
                    if not (Fraction(1, 3) < pr(P, x, p[x]) < Fraction(2, 3)):
                        bad3 += 1
    print(f"[L1 n=5] 2-cycles seen={two} p!=1/2: {bad2};  3-cycles seen={three} p not interior: {bad3}")

    # ---------- L4 over unlabeled classes n<=8:  |Aut|>1 => interior pair exists
    for n in (6, 7, 8):
        cls = PM.gen_unlabeled(n)
        aut_gt1 = interior = 0
        bad = 0
        tight_bad = 0
        for cf, rep in cls.items():
            tot, P = L.profile(rep, n)
            fair, boundary, inn, tight = L.classify(tot, P)
            a = PE.aut_count(rep, n)
            if a > 1:
                aut_gt1 += 1
                if inn:
                    interior += 1
                else:
                    bad += 1
                    print("   |Aut|>1 without interior pair:", rep, a)
            if tight and a != 1:
                tight_bad += 1
        print(f"[L4 n={n}] classes={len(cls)}  |Aut|>1: {aut_gt1}  of which with an interior "
              f"pair: {interior}   violations: {bad}   tight with |Aut|>1: {tight_bad}")

    # ---------- L5  (all-extreme => dominant order) at n=5,6
    for n in (5, 6):
        checked = bad = 0
        for down in L.C.gen_posets(n):
            tot, P = L.profile(down, n)
            if L.classify(tot, P)[2]:
                continue
            for els in three_antichains(down, n):
                checked += 1
                ok = any(all(pr(P, x, y) >= Fraction(2, 3) for x, y in
                             ((u, v), (v, w), (u, w)))
                         for u, v, w in itertools.permutations(els))
                if not ok:
                    bad += 1
                    print("   no dominant order:", down)
        print(f"[L5 n={n}] 3-antichains in all-extreme posets={checked} without dominant order: {bad}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Experiment 1 (T3): what does a boundary pair force, locally?

Full enumeration n=4..6.  For every poset compute the pair profile and record:
  - tight or not, #interior pairs, #boundary-fair pairs
  - width, width>=3 with a 3-antichain, and whether ALL pairs are extreme
  - for every boundary pair (x,y) with p in {1/3,2/3}: local statistics
Also verifies p == #exts(x before y)/e(P) by brute force permutation at n<=5.
"""
import sys, itertools, json
from fractions import Fraction
from collections import Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L


def brute_profile(down, n):
    tot = 0
    cnt = Counter()
    for perm in itertools.permutations(range(n)):
        pos = [0] * n
        for k, e in enumerate(perm):
            pos[e] = k
        ok = True
        for j in range(n):
            for i in L.bits(down[j]):
                if pos[i] > pos[j]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        tot += 1
        for x in range(n):
            for y in range(n):
                if x != y and pos[x] < pos[y]:
                    cnt[(x, y)] += 1
    return tot, cnt


def main():
    # ---- A. definition check: cnt/total really is P(x before y)
    bad = 0
    checked = 0
    for n in (4, 5):
        for down in L.C.gen_posets(n):
            tot, P = L.profile(down, n)
            bt, bc = brute_profile(down, n)
            checked += 1
            if tot != bt:
                bad += 1
                continue
            for (x, y), q in P.items():
                if Fraction(bc[(x, y)], bt) != q:
                    bad += 1
                    break
    print(f"[A] pair-face vs brute-force permutations: checked={checked} mismatches={bad}")

    # ---- B. full census n=4..6
    for n in (4, 5, 6):
        stats = Counter()
        examples = {}
        for down in L.C.gen_posets(n):
            tot, P = L.profile(down, n)
            fair, boundary, interior, tight = L.classify(tot, P)
            w = L.width_of(down, n)
            all_extreme = not interior
            stats["posets"] += 1
            if not P:
                stats["chains"] += 1
                continue
            if tight:
                stats["tight"] += 1
            if all_extreme:
                stats["all_extreme"] += 1
            if all_extreme and w >= 3:
                stats["all_extreme_width>=3"] += 1
                examples.setdefault("all_extreme_width>=3", []).append((down, tot, P, w))
            if boundary and w >= 3:
                stats["boundary_width>=3"] += 1
                examples.setdefault("boundary_width>=3", []).append((down, tot, P, w))
            if boundary and all_extreme:
                stats["boundary_and_all_extreme"] += 1
                examples.setdefault("boundary_and_all_extreme", []).append((down, tot, P, w))
            if boundary:
                stats["boundary"] += 1
                if w >= 3:
                    stats["boundary_and_w>=3"] += 1
            if interior:
                stats["has_interior"] += 1
            stats[f"width{w}"] += 1
        print(f"\n[B n={n}] {dict(stats)}")
        for k, v in examples.items():
            print(f"   {k}: {len(v)} examples")
            for down, tot, P, w in v[:4]:
                print(f"     down={down} e={tot} width={w} prof={ {p: str(q) for p, q in P.items() if Fraction(1,3) <= q <= Fraction(2,3)} }")

    # ---- C. n=6: the tight set vs block model, and are there tight width>=3
    n = 6
    tight_downs = []
    for down in L.C.gen_posets(n):
        tot, P = L.profile(down, n)
        fair, boundary, interior, tight = L.classify(tot, P)
        if tight:
            tight_downs.append(down)
    print(f"\n[C n=6] tight labeled = {len(tight_downs)}  expected 6!*(c6-1)=720*5={720*5}")
    # canonical classes
    import peel_explore as PE
    classes = {}
    for down in tight_downs:
        key = PE.canonical(down, n)
        classes.setdefault(key, 0)
        classes[key] += 1
    print(f"[C n=6] tight classes = {len(classes)};  mult values = {sorted(set(classes.values()))}")


if __name__ == "__main__":
    main()

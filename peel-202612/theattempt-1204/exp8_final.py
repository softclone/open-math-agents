#!/usr/bin/env python3
"""Experiment 8: final face checks cited by the three desk2 memos.

(a) level dictionary:  level-vector(block posets, >=1 B3) == {comps of n-1 avoiding 22} + [1]
    minus the all-1s word;  count identity [x^(n-1)]A - 1 = c(n)-1
(b) escape class == measured JSON at n=8,9 (layer vectors, e(P), |Aut|, #interior, p)
(c) per-n |Aut| histogram of E(n)
(d) n=6 labeled: every all-extreme poset has width <= 2
"""
import sys, json, math
from collections import Counter
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L
from exp5_t2t5 import series, comps, adj22, escape_layers


def height_levels(down, n):
    h = [0] * n
    for _ in range(n):
        for x in range(n):
            if down[x]:
                h[x] = max(h[y] for y in L.bits(down[x])) + 1
    cnt = Counter(h)
    return tuple(cnt[k] for k in range(max(h) + 1)) if n else ()


def main():
    N = 12
    A = series([1, 0, 1], [1, -1, 0, -1], N)
    c = L.cseq(N)
    print("(a) level dictionary")
    for n in range(3, 12):
        lv = set()
        for cp in L.compositions_13(n):
            if 3 in cp:
                lv.add(height_levels(L.block_poset(cp), n))
        built = set(tuple(list(w) + [1]) for w in comps(n - 1) if not adj22(w))
        built.discard(tuple([1] * n))
        print(f"   n={n:2d}: block vectors={len(lv):2d}  dict-minus-chain={len(built):2d}  "
              f"equal={lv == built}   [x^(n-1)]A-1={int(A[n-1]) - 1}  c(n)-1={c[n] - 1}")

    print("\n(b) escape class vs data/peel-escape-families.json")
    js = json.load(open("C:/Users/user/shop4/data/peel-escape-families.json"))
    for n in (8, 9):
        mine = [tuple(x) for x in escape_layers(n)]
        theirs = [tuple(r["layers_bottom_to_top"]) for r in js[str(n)]]
        print(f"   n={n}: mine={sorted(mine)}")
        print(f"         json={sorted(theirs)}   equal={sorted(mine) == sorted(theirs)}")
        for lay in mine:
            P = L.layer_poset(lay)
            tot, prof = L.profile(P, n)
            fair, boundary, interior, tight = L.classify(tot, prof)
            print(f"      {list(lay)}: e={tot} width={L.width_of(P, n)} aut={math.prod(math.factorial(a) for a in lay)}"
                  f" #interior={len(interior)} p={sorted({str(q) for _, q in interior})} tight={tight}"
                  f" boundary={len(boundary)}")

    print("\n(c) |Aut| per level")
    for n in range(8, 12):
        h = Counter(math.prod(math.factorial(a) for a in lay) for lay in escape_layers(n))
        print(f"   n={n:2d}: |E|={sum(h.values()):2d}  histogram={dict(sorted(h.items()))}")

    print("\n(d) n=6 labeled: all-extreme => width <= 2")
    bad = 0
    tot_ext = 0
    for down in L.C.gen_posets(6):
        e, P = L.profile(down, 6)
        if L.classify(e, P)[2]:
            continue
        tot_ext += 1
        if L.width_of(down, 6) > 2:
            bad += 1
    print(f"   all-extreme labeled posets={tot_ext}  width>2: {bad}")

    print("\n(e) odd-order rigidity lemma: no S subset of {1..k-1} with exactly one of each pair")
    print("    {j,k-j} satisfying (i) every triple summing to k meets S and (ii) no triple of S sums to k")
    for k in range(5, 32, 2):
        tri = [(a, b, k - a - b) for a in range(1, k) for b in range(1, k - a) if k - a - b >= 1]
        pairs = [(j, k - j) for j in range(1, (k + 1) // 2)]
        found = 0
        for bits in range(1 << len(pairs)):
            S = {b if (bits >> i) & 1 else a for i, (a, b) in enumerate(pairs)}
            if all(any(t in S for t in tr) for tr in tri) and all(not all(t in S for t in tr) for tr in tri):
                found += 1
        print(f"   k={k:2d}: #triples={len(tri):3d}  valid S: {found}")
        assert found == 0


if __name__ == "__main__":
    main()

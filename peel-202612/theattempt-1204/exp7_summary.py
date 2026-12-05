#!/usr/bin/env python3
"""Experiment 7: consolidated numbers cited in the desk2 documents (GP841).

 - widths of the 19 all-extreme classes at n=9 (exp3 skipped width for n>8)
 - non-vacuous dominant-order check: 3-antichains whose three pair-probabilities
   are all extreme  =>  a dominant order exists
 - the "tight/chain/escape" ledger per n
"""
import sys, json, itertools, math
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L
import peel_explore as PE


def pr(P, x, y):
    return P[(min(x, y), max(x, y))] if x < y else 1 - P[(min(x, y), max(x, y))]


def main():
    # ---- 1. widths of the all-extreme classes at n=9
    d9 = json.load(open("exp3-n9.json"))
    rows = d9["all_extreme_rows"]
    print(f"[n=9] all-extreme classes: {len(rows)}")
    ws = []
    for rep, e, w, tight, nb in rows:
        ww = L.width_of(tuple(rep), 9)
        ws.append((ww, e, tight, nb))
    from collections import Counter
    print("   width histogram:", dict(Counter(w for w, _, _, _ in ws)))
    print("   (width, e, tight, #boundary) rows:", sorted(set(ws)))

    # ---- 2. tight/chain/escape ledger
    c = L.cseq(13)
    print("\n n | classes | tight(=block) | chain | all-extreme | non-tight w/ interior")
    for n in (7, 8, 9):
        dd = json.load(open(f"exp3-n{n}.json"))
        st = dd["stats"]
        print(f"{n:2d} | {dd['classes']:7d} | {st['tight']:13d} | {1:5d} | {st['all_extreme']:11d} |"
              f" {st['nontight_with_interior']:10d}")
    print("   c(n)-1 for n=7,8,9 =", c[7] - 1, c[8] - 1, c[9] - 1)

    # ---- 3. non-vacuous dominant-order check (n=5,6): every 3-antichain whose
    #        three pair probabilities are ALL extreme has a dominant order.
    for n in (5, 6):
        chk = ok = bad = 0
        for down in L.C.gen_posets(n):
            tot, P = L.profile(down, n)
            for A in range(1 << n):
                if bin(A).count("1") != 3:
                    continue
                els = L.bits(A)
                up = L.up_masks(down, n)
                if any((down[b] >> a) & 1 or (up[b] >> a) & 1
                       for a, b in itertools.combinations(els, 2)):
                    continue
                a, b, cc = els
                vals = [pr(P, a, b), pr(P, b, cc), pr(P, cc, a)]
                if any(Fraction(1, 3) < v < Fraction(2, 3) for v in vals):
                    continue
                chk += 1
                if any(all(pr(P, x, y) >= Fraction(2, 3) for x, y in ((u, v), (v, w), (u, w)))
                       for u, v, w in itertools.permutations(els)):
                    ok += 1
                else:
                    bad += 1
        print(f"[L5' n={n}] 3-antichains with all three pairs extreme: {chk}  "
              f"with dominant order: {ok}  without: {bad}")

    # ---- 4. census faces for the docs
    print("\n[ledger] n | c(n) | t(n)=c(n)-1 | n!*t(n) | measured tight(n)")
    census = {3: 6, 4: 48, 5: 360, 6: 3600, 7: 40320, 8: 483840, 9: 6531840,
              10: math.factorial(10) * 27, 11: math.factorial(11) * 40}
    for n in range(3, 12):
        print(f"  {n:2d} | {c[n]:4d} | {c[n]-1:10d} | {math.factorial(n)*(c[n]-1):13d} | {census[n]:13d}")


if __name__ == "__main__":
    main()

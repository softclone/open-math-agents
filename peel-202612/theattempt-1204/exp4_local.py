#!/usr/bin/env python3
"""Experiment 4 (T3): local structure forced by a boundary pair.

For every poset n<=6 and every incomparable boundary pair (x,y) with
p(x,y)=2/3 (resp 1/3), test candidate local predicates:
  P1  exists z with z<y and z || x        (y has a private predecessor vs x)
  P2  exists z with x<z and z || y
  P3  exists z with z<y                  (y not minimal)
  P4  exists z with x<z                  (x not maximal)
  P5  exists z incomparable to both
  P6  exists z with z<y, z||x  AND  exists z' with x<z', z'||y
Report how many boundary pairs satisfy / violate each, restricted to
tight posets (where every pair is extreme).
"""
import sys
from fractions import Fraction
from collections import Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L


def rel(down, up, i, j):
    if (down[j] >> i) & 1:
        return "<"
    if (up[j] >> i) & 1 or (down[i] >> j) & 1:
        return ">"
    return "||"


def main():
    for n in (5, 6):
        cnt = Counter()
        for down in L.C.gen_posets(n):
            tot, P = L.profile(down, n)
            fair, boundary, interior, tight = L.classify(tot, P)
            if not boundary:
                continue
            up = L.up_masks(down, n)
            for (x, y), q in boundary:
                if q not in (Fraction(1, 3), Fraction(2, 3)):
                    continue
                if rel(down, up, x, y) != "||":
                    continue
                bucket = "tight" if tight else "nontight"
                cnt[(bucket, "pairs")] += 1
                p1 = any(rel(down, up, z, y) == "<" and rel(down, up, z, x) == "||"
                         for z in range(n) if z not in (x, y))
                p2 = any(rel(down, up, x, z) == "<" and rel(down, up, z, y) == "||"
                         for z in range(n) if z not in (x, y))
                p3 = any(rel(down, up, z, y) == "<" for z in range(n) if z not in (x, y))
                p4 = any(rel(down, up, x, z) == "<" for z in range(n) if z not in (x, y))
                p5 = any(rel(down, up, z, x) == "||" and rel(down, up, z, y) == "||"
                         for z in range(n) if z not in (x, y))
                for nm, v in (("P1", p1), ("P2", p2), ("P3", p3), ("P4", p4), ("P5", p5)):
                    cnt[(bucket, nm)] += 1 if v else 0
                    cnt[(bucket, nm + "_fail")] += 0 if v else 1
                if not (p1 or p2):
                    cnt[(bucket, "neither_P1_P2")] += 1
        print(f"\n[n={n}]")
        for b in ("tight", "nontight"):
            if cnt[(b, "pairs")]:
                print(f"  {b}: pairs={cnt[(b,'pairs')]}  " +
                      "  ".join(f"{k}={cnt[(b,k)]}" for k in ("P1", "P2", "P3", "P4", "P5", "neither_P1_P2")))


if __name__ == "__main__":
    main()

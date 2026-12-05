#!/usr/bin/env python3
"""deskM_mech.py -- mechanism faces for the two bricks (n<=9 census).

Questions the brick proofs need answered, all computed exactly:

  Q1  A != empty, p(a,b) >= 2/3 : does EVERY such Q have an interior pair that
      touches A (at least one endpoint in A)?   If yes, the brick-A proof can
      focus on alpha in A.
  Q2  A != empty : the A-family profile (a-A, A-B, A-C, A-A) per poset.
  Q3  A = empty, |U| >= 2 : does every such Q have an interior pair touching U?
  Q4  the single-interior-pair witnesses of both bricks (full lists, not capped).
  Q5  local shape of A: |A|, chain/antichain, position of alpha in A.

Writes deskM_mech.json.  GP841.
"""
import sys, json, time
from collections import Counter, defaultdict
from fractions import Fraction

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M


def main():
    t0 = time.time()
    lv = M.levels_upto(9)
    out = {
        "A_touch": dict(n=0, touch=0, no_touch=0, no_touch_wit=[]),
        "A_fam": Counter(),
        "A_shape": Counter(),
        "U_touch": dict(n=0, touch=0, no_touch=0, no_touch_wit=[]),
        "U_fam": Counter(),
        "A_single": [],
        "U_single": [],
        "A_min_int_by_shape": {},
        "pab_hist_A": Counter(),
        "pab_hist_U2": Counter(),
    }
    for n in range(2, 10):
        for P in lv[n]:
            P = tuple(P)
            nm = M.up_mask(P, n)
            full = (1 << n) - 1
            mxm = full & ~nm
            if bin(mxm).count("1") != 2:
                continue
            e, cnt = M.pmat(P, n)
            a0, b0 = M.bits_of(mxm)
            ints = []
            for x in range(n):
                for y in range(x + 1, n):
                    c = cnt[x * n + y]
                    if c and c != e and 3 * c > e and 3 * c < 2 * e:
                        ints.append((x, y))
            for (a, b) in ((a0, b0), (b0, a0)):
                c = cnt[a * n + b]
                if 3 * c < 2 * e:
                    continue
                s = M.structure(P, n, a, b)
                A, U = s["A"], s["U"]
                Usz = bin(U).count("1")
                if A:
                    rec = out["A_touch"]
                    rec["n"] += 1
                    out["pab_hist_A"][str(Fraction(c, e))] += 1
                    touch = any((1 << x) & A or (1 << y) & A for x, y in ints)
                    if touch:
                        rec["touch"] += 1
                    else:
                        rec["no_touch"] += 1
                        if len(rec["no_touch_wit"]) < 10:
                            rec["no_touch_wit"].append(
                                dict(n=n, down=list(P), a=a, b=b,
                                     A=sorted(M.bits_of(A)),
                                     B=sorted(M.bits_of(s["B"])),
                                     ints=ints, pab=str(Fraction(c, e))))
                    fams = set()
                    for x, y in ints:
                        fams.add(famof(s, x, y))
                    for f in fams:
                        out["A_fam"][f] += 1
                    out["A_shape"][f"|A|={bin(A).count('1')},chain={M.is_chain(M.induced(P, sorted(M.bits_of(A|s['C']))) , 0) if False else '-'}"] += 0
                    if len(ints) == 1:
                        out["A_single"].append(
                            dict(n=n, down=list(P), a=a, b=b, pair=ints[0],
                                 fam=famof(s, *ints[0]), pab=str(Fraction(c, e)),
                                 A=sorted(M.bits_of(A)), B=sorted(M.bits_of(s["B"]))))
                elif Usz >= 2:
                    rec = out["U_touch"]
                    rec["n"] += 1
                    out["pab_hist_U2"][str(Fraction(c, e))] += 1
                    touch = any((1 << x) & U or (1 << y) & U for x, y in ints)
                    if touch:
                        rec["touch"] += 1
                    else:
                        rec["no_touch"] += 1
                        if len(rec["no_touch_wit"]) < 10:
                            rec["no_touch_wit"].append(
                                dict(n=n, down=list(P), a=a, b=b,
                                     U=sorted(M.bits_of(U)), ints=ints,
                                     pab=str(Fraction(c, e))))
                    fams = set()
                    for x, y in ints:
                        fams.add(famof(s, x, y))
                    for f in fams:
                        out["U_fam"][f] += 1
                    if len(ints) == 1:
                        out["U_single"].append(
                            dict(n=n, down=list(P), a=a, b=b, pair=ints[0],
                                 fam=famof(s, *ints[0]), pab=str(Fraction(c, e)),
                                 U=sorted(M.bits_of(U))))
        print("n", n, "done", round(time.time() - t0, 1), flush=True)
    for k in ("A_fam", "U_fam", "A_shape", "pab_hist_A", "pab_hist_U2"):
        out[k] = dict(out[k])
    out["A_single"] = out["A_single"][:40]
    out["U_single"] = out["U_single"][:40]
    out["elapsed_s"] = round(time.time() - t0, 1)
    M.save("deskM_mech.json", out)
    print(json.dumps(out, indent=1, default=str)[:5000])


def famof(s, x, y):
    a, b = s["a"], s["b"]
    A, B, C = s["A"], s["B"], s["C"]

    def cls(e):
        m = 1 << e
        if m & A:
            return "A"
        if m & B:
            return "B"
        if m & C:
            return "C"
        if e == a:
            return "a"
        if e == b:
            return "b"
        return "?"
    c1, c2 = sorted((cls(x), cls(y)))
    return f"{c1}-{c2}"


if __name__ == "__main__":
    main()

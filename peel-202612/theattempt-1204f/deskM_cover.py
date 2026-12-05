#!/usr/bin/env python3
"""deskM_cover.py -- theorem coverage of the two bricks on the n<=9 census.

For every A-non-empty orientation with p(a,b) >= 2/3, and every U2-orientation:

  brick A flags:  C == empty            -> M-XA  (Theorem X: Q = (A+a) (+) (B+b))
                  twins inside A        -> M-TWIN
  brick U2 flags: I_a == empty          -> M-X   (Theorem X: a isolated)
                  twins inside U        -> M-TWIN
                  U above all of I_a    -> L-U2-SERIES (deskL 7.3)
                  R a block chain       -> L-U2-BC (deskL 13.3)

and the remainder (no theorem applies).  Also records the smallest remainder
witnesses so the next attacker knows what the uncovered majority looks like.

Writes deskM_cover.json.
"""
import sys, json, time
from collections import Counter
from fractions import Fraction

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M


def twins_in(P, n, mask):
    """(down,up)-twin pairs inside the label set `mask`."""
    up = [0] * n
    for w in range(n):
        for z in M.bits_of(P[w]):
            up[z] |= 1 << w
    seen = {}
    out = []
    for x in M.bits_of(mask):
        key = (P[x] & ~(1 << x), up[x] & ~(1 << x))
        if key in seen:
            out.append((seen[key], x))
        seen[key] = x
    return out


def series_split(P, n):
    """True iff Q = Q1 (+) Q2 with both parts nonempty."""
    for mask in range(1, (1 << n) - 1):
        lo = [i for i in range(n) if (mask >> i) & 1]
        hi = [i for i in range(n) if not ((mask >> i) & 1)]
        if all((P[j] >> i) & 1 for i in lo for j in hi):
            return True
    return False


def main():
    t0 = time.time()
    lv = M.levels_upto(9)
    out = dict(brickA=dict(total=0, C_empty=0, twinsA=0, covered=0, rest=0,
                           rest_wit=[], rest_by_n=Counter()),
               brickU2=dict(total=0, Ia_empty=0, twinsU=0, series=0, R_bc=0,
                            covered=0, rest=0, rest_wit=[], rest_by_n=Counter(),
                            R_ifree=0, R_ifree_nobc=0))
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
            for (a, b) in ((a0, b0), (b0, a0)):
                c = cnt[a * n + b]
                if 3 * c < 2 * e:
                    continue
                s = M.structure(P, n, a, b)
                if s["A"] != 0:
                    rec = out["brickA"]
                    rec["total"] += 1
                    cov = False
                    if s["C"] == 0:
                        rec["C_empty"] += 1
                        cov = True
                    if twins_in(P, n, s["A"]):
                        rec["twinsA"] += 1
                        cov = True
                    if cov:
                        rec["covered"] += 1
                    else:
                        rec["rest"] += 1
                        rec["rest_by_n"][n] += 1
                        if len(rec["rest_wit"]) < 8:
                            rec["rest_wit"].append(
                                dict(n=n, down=list(P), a=a, b=b, A=s["A"],
                                     B=s["B"], C=s["C"],
                                     series=series_split(P, n),
                                     pab=str(Fraction(c, e))))
                elif bin(s["U"]).count("1") >= 2:
                    rec = out["brickU2"]
                    rec["total"] += 1
                    keep = [i for i in range(n) if i != a and i != b]
                    R = M.induced(P, keep)
                    m = s["m"]
                    cov = False
                    if s["Ia"] == 0:
                        rec["Ia_empty"] += 1
                        cov = True
                    if twins_in(P, n, s["U"]):
                        rec["twinsU"] += 1
                        cov = True
                    # U above all of I_a  (series)
                    ser = (s["Ia"] == 0) or all(
                        (P[u] >> i) & 1 for u in M.bits_of(s["U"])
                        for i in M.bits_of(s["Ia"]))
                    if ser and s["Ia"] != 0:
                        rec["series"] += 1
                        cov = True
                    if M.is_block_chain(R, m):
                        rec["R_bc"] += 1
                        cov = True
                    if M.interior_free(R, m):
                        rec["R_ifree"] += 1
                        if not M.is_block_chain(R, m):
                            rec["R_ifree_nobc"] += 1
                    if cov:
                        rec["covered"] += 1
                    else:
                        rec["rest"] += 1
                        rec["rest_by_n"][n] += 1
                        if len(rec["rest_wit"]) < 10:
                            rec["rest_wit"].append(
                                dict(n=n, down=list(P), a=a, b=b, U=s["U"],
                                     m=m, pab=str(Fraction(c, e)),
                                     R_bc=M.is_block_chain(R, m),
                                     R_ifree=M.interior_free(R, m),
                                     series=ser))
        print("n", n, round(time.time() - t0, 1), flush=True)
    for k in ("brickA", "brickU2"):
        out[k]["rest_by_n"] = {str(a): b for a, b in sorted(out[k]["rest_by_n"].items())}
    out["elapsed_s"] = round(time.time() - t0, 1)
    M.save("deskM_cover.json", out)
    print(json.dumps(out, indent=1, default=str)[:3500])


if __name__ == "__main__":
    main()

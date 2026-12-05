#!/usr/bin/env python3
"""deskM_probe.py -- mechanism scan for the two bricks, n<=9 census.

For every |Max|=2 poset in the full unlabeled census n<=9 and every orientation
(a,b) with p(a,b) >= 2/3 (which is exactly "a = the ~-least maximal" whenever Q
is interior-free, by F1):

  * structure (A, B, C, U, |U|, m=|R|),
  * the exact D-statistic  D = sum_tau (|R|-1-k_I(tau)) = e(R+a) - e(R),
    and the predicted law  p(a,b) = (D+e)/(D+2e)   [A = empty only],
  * p(a,u) for every maximal u of R (predicted D/(D+2e)),
  * the interior pairs of Q, classified into families:
      - 'A-pair'   : both endpoints in A
      - 'B-pair'   : both in B (=U)
      - 'AB'       : one in A, one in B
      - 'a-A','a-B','a-C' : (a,x) with x in A/B/C
      - 'b-*'
      - 'R-mixed'  : inside R, not covered above
      - 'rare'     : touches both a and b (impossible) or other
    and the *first* interior pair in a canonical order is recorded.

Writes deskM_probe.json.  GP841.
"""
import sys, time, json
from collections import Counter, defaultdict
from fractions import Fraction

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M

NMAX = 9


def fam(st_, x, y):
    """family label of an unordered pair {x,y} (labels) in the |Max|=2 slice."""
    a, b = st_["a"], st_["b"]
    A, B, C = st_["A"], st_["B"], st_["C"]
    bx, by = 1 << x, 1 << y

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
    if c1 == "A" and c2 == "A":
        return "A-A"
    if c1 == "B" and c2 == "B":
        return "B-B"
    if c1 == "A" and c2 == "B":
        return "A-B"
    if c1 == "C" and c2 == "C":
        return "C-C"
    if c1 == "A" and c2 == "C":
        return "A-C"
    if c1 == "B" and c2 == "C":
        return "B-C"
    if c1 == "A" and c2 == "a":
        return "a-A"
    if c1 == "a" and c2 == "B":
        return "a-B"
    if c1 == "a" and c2 == "C":
        return "a-C"
    if c1 == "b" and c2 == "A":
        return "b-A"
    if c1 == "B" and c2 == "b":
        return "b-B"
    if c1 == "C" and c2 == "b":
        return "b-C"
    if c1 == "a" and c2 == "b":
        return "a-b"
    return f"{c1}-{c2}"


def main():
    t0 = time.time()
    lv = M.levels_upto(9)
    out = {
        "nmax": NMAX,
        "two_max_per_n": {},
        "ifree_cells": [],
        "A_nonempty": {"n": 0, "no_int": [], "fam_counts": Counter(),
                       "min_int": None, "single_int_fam": Counter()},
        "A_empty_U2": {"n": 0, "ifree": [], "fam_counts_u2": Counter(),
                       "single_int_fam": Counter()},
        "law_D": {"checked": 0, "bad": []},
        "law_pau": {"checked": 0, "bad": [], "bad_n": 0},
        "dichotomy": {"ifree_D_eq_e": 0, "ifree_D_ge_4e": 0, "ifree_other": []},
        "numface_ifree_pab": Counter(),
        "U_hist_ifree": Counter(),
    }

    for n in range(2, NMAX + 1):
        cnt2 = 0
        for P in lv[n]:
            P = tuple(P)
            mm = M.two_max(P, n)
            if mm is None:
                continue
            cnt2 += 1
            e, cntm = M.pmat(P, n)
            a0, b0 = mm
            for (a, b) in ((a0, b0), (b0, a0)):
                c = cntm[a * n + b]
                if 3 * c < 2 * e:
                    continue                      # p(a,b) < 2/3: not the ~-least
                st = M.structure(P, n, a, b)
                ifree = True
                ints = []
                for x in range(n):
                    for y in range(x + 1, n):
                        cc = cntm[x * n + y]
                        if cc == 0 or cc == e:
                            continue
                        if 3 * cc > e and 3 * cc < 2 * e:
                            ints.append((x, y))
                            ifree = False
                # ---- D statistic and laws (A empty only)
                if st["A"] == 0:
                    m = st["m"]
                    keep = [i for i in range(n) if i != a and i != b]
                    R = M.induced(P, keep)
                    idx = {v: k for k, v in enumerate(keep)}
                    Ia_rel = 0
                    for i in M.bits_of(st["Ia"]):
                        Ia_rel |= 1 << idx[i]
                    eR, _ = M.pmat(R, m)
                    Qa = tuple(R) + (Ia_rel,)
                    eQa, _ = M.pmat(Qa, m + 1)
                    D = eQa - eR
                    pred = Fraction(D + eR, D + 2 * eR)
                    got = Fraction(c, e)
                    out["law_D"]["checked"] += 1
                    if pred != got:
                        out["law_D"]["bad"].append((n, P, a, b, str(pred), str(got)))
                    # p(a,u) for maximal u of R
                    for u in M.maximal(R, m):
                        cu = cntm[a * n + keep[u]]
                        pred_u = Fraction(D, D + 2 * eR)
                        got_u = Fraction(cu, e)
                        out["law_pau"]["checked"] += 1
                        if pred_u != got_u:
                            out["law_pau"]["bad_n"] += 1
                            if len(out["law_pau"]["bad"]) < 20:
                                out["law_pau"]["bad"].append(
                                    (n, list(P), a, b, keep[u], str(pred_u), str(got_u)))
                    if ifree:
                        if D == eR:
                            out["dichotomy"]["ifree_D_eq_e"] += 1
                        elif D >= 4 * eR:
                            out["dichotomy"]["ifree_D_ge_4e"] += 1
                        else:
                            out["dichotomy"]["ifree_other"].append(
                                (n, P, a, b, D, eR))
                # ---- cell record
                if ifree:
                    out["ifree_cells"].append(
                        dict(n=n, down=list(P), a=a, b=b, A=st["A"], B=st["B"],
                             U=st["U"], m=st["m"], pab=str(Fraction(c, e))))
                    out["numface_ifree_pab"][str(Fraction(c, e))] += 1
                    out["U_hist_ifree"][st["U"]] += 1
                    continue
                # ---- mechanism bookkeeping (non-interior-free only)
                fams = Counter(fam(st, x, y) for x, y in ints)
                if st["A"] != 0:
                    rec = out["A_nonempty"]
                    rec["n"] += 1
                    for f in fams:
                        rec["fam_counts"][f] += 1
                    if len(ints) == 1:
                        rec["single_int_fam"][list(fams)[0]] += 1
                elif bin(st["U"]).count("1") >= 2:
                    rec = out["A_empty_U2"]
                    rec["n"] += 1
                    for f in fams:
                        rec["fam_counts_u2"][f] += 1
                    if len(ints) == 1:
                        rec["single_int_fam"][list(fams)[0]] += 1
        out["two_max_per_n"][str(n)] = cnt2
        print(f"n={n}: |Max|=2 {cnt2}  ({time.time()-t0:.0f}s)", flush=True)

    out["A_nonempty"]["fam_counts"] = dict(out["A_nonempty"]["fam_counts"])
    out["A_nonempty"]["single_int_fam"] = dict(out["A_nonempty"]["single_int_fam"])
    out["A_empty_U2"]["fam_counts_u2"] = dict(out["A_empty_U2"]["fam_counts_u2"])
    out["A_empty_U2"]["single_int_fam"] = dict(out["A_empty_U2"]["single_int_fam"])
    out["numface_ifree_pab"] = dict(out["numface_ifree_pab"])
    out["U_hist_ifree"] = dict(out["U_hist_ifree"])
    out["law_D"]["checked"] = out["law_D"]["checked"]
    out["law_D"]["bad"] = out["law_D"]["bad"][:20]
    out["total_two_max"] = sum(out["two_max_per_n"].values())
    out["elapsed_s"] = round(time.time() - t0, 1)
    M.save("deskM_probe.json", out)
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ("ifree_cells",)}, indent=1, default=str)[:6000])
    print("elapsed", out["elapsed_s"])


if __name__ == "__main__":
    main()

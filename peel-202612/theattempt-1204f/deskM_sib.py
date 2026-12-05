#!/usr/bin/env python3
"""deskM_sib.py -- the sibling formula (Theorem M-SIB-X).

If u in U is maximal in R with down-set exactly I_a ("u is a sibling of a"), then

    p(a,u) = (D - C_u) / (D + 2 e_R),      C_u := sum_{x in U, x != u} c_R(u,x),

where c_R(u,x) = #LE(R) with u before x, D = e(R+a)-e(R), e_R = e(R).  Hence
p(a,u) <= D/(D+2e_R) < p(a,b) = (D+e_R)/(D+2e_R), and (a,u) is an INTERIOR pair
whenever e_R <= D < 4 e_R and u precedes every other element of U in every LE of R
(C_u = 0).

Faces:
  Y1  the exact formula, every sibling instance at n <= 9
  Y2  the inequality p(a,u) <= D/(D+2e)  (0 violations)
  Y3  the interior criterion (C_u = 0, e <= D < 4e) -> p in (1/3,2/3)
  Y4  p(a,u) = 1/3  <=>  C_u = (2/3)(D-e): tabulate the cases with p = 1/3 and D = e

Writes deskM_sib.json.
"""
import sys, json, time
from collections import Counter
from fractions import Fraction

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M


def main():
    t0 = time.time()
    lv = M.levels_upto(9)
    out = dict(tested=0, bad=[], bound_bad=[], crit=0, crit_bad=[],
               pvals=Counter(), p_eq_third=0, p_eq_third_with_D_eq_e=0,
               p_eq_third_cases=[], Deq_e=0, Deq_e_sib=0)
    for n in range(4, 10):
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
                    continue
                keep = [i for i in range(n) if i != a and i != b]
                R = M.induced(P, keep)
                m = s["m"]
                idx = {v: k for k, v in enumerate(keep)}
                Ia_rel = 0
                for i in M.bits_of(s["Ia"]):
                    Ia_rel |= 1 << idx[i]
                eR, cR = M.pmat(R, m)
                eQa, _ = M.pmat(tuple(R) + (Ia_rel,), m + 1)
                D = eQa - eR
                mxR = set(M.maximal(R, m))
                uls = M.bits_of(s["U"])
                if D == eR:
                    out["Deq_e"] += 1
                sib_here = False
                for u in uls:
                    if keep.index(u) not in mxR:
                        continue
                    if (P[u] & s["R"]) != s["Ia"]:
                        continue
                    sib_here = True
                    cu = sum(cR[keep.index(u) * m + keep.index(x)]
                             for x in uls if x != u)
                    pred = Fraction(D - cu, D + 2 * eR)
                    got = Fraction(cnt[a * n + u], e)
                    out["tested"] += 1
                    out["pvals"][str(got)] += 1
                    if pred != got:
                        out["bad"].append((n, list(P), a, b, u, str(pred), str(got)))
                    if got > Fraction(D, D + 2 * eR):
                        out["bound_bad"].append((n, list(P), a, b, u,
                                                 str(got), str(Fraction(D, D + 2 * eR))))
                    # Y3 criterion
                    if cu == 0 and eR <= D < 4 * eR:
                        out["crit"] += 1
                        if not (Fraction(1, 3) < got < Fraction(2, 3)):
                            out["crit_bad"].append((n, list(P), a, b, u, str(got)))
                    # Y4
                    if got == Fraction(1, 3):
                        out["p_eq_third"] += 1
                        if len(out["p_eq_third_cases"]) < 8:
                            out["p_eq_third_cases"].append(
                                (n, list(P), a, b, u, D, eR, cu))
                        if D == eR:
                            out["p_eq_third_with_D_eq_e"] += 1
                        # predicted: cu == 2(D-e)/3
                        if 3 * cu != 2 * (D - eR):
                            out["crit_bad"].append(("Y4", n, list(P), a, b, u))
                if sib_here and D == eR:
                    out["Deq_e_sib"] += 1
                # Y5: all-sibling case (every element of U is a sibling)
                Usz2 = bin(s["U"]).count("1")
                if Usz2 >= 2:
                    okall = all(keep.index(u) in mxR and (P[u] & s["R"]) == s["Ia"]
                                for u in M.bits_of(s["U"]))
                    if okall:
                        out.setdefault("allsib", Counter())[Usz2] += 1
        print("n", n, round(time.time() - t0, 1), flush=True)
    out["allsib"] = {str(k): v for k, v in sorted(out.get("allsib", {}).items())}
    out["pvals_n"] = len(out["pvals"])
    out["pvals"] = dict(out["pvals"])
    for k in ("bad", "bound_bad", "crit_bad", "p_eq_third_cases"):
        out[k] = out[k][:8]
    out["elapsed_s"] = round(time.time() - t0, 1)
    M.save("deskM_sib.json", out)
    print(json.dumps({k: (v if not isinstance(v, dict) else len(v)) for k, v in out.items()},
                     default=str)[:1200])


if __name__ == "__main__":
    main()

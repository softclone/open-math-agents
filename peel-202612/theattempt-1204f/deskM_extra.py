#!/usr/bin/env python3
"""deskM_extra.py -- extra faces: the |B|=1 face, the K-CREATE-LOW block-chain
face, the ledger face on the 27 cells, and the M-SUM corollaries.

 X1  |B| = 1 with A != empty: the p(a,b) distribution over the n<=9 census.
     (motivated by A2's B_one = 0: no |B|=1, A!=empty orientation reached 2/3
      at n<=9 -- this face measures the actual range)
 X2  K-CREATE-LOW on its whole hypothesis class at n<=12: every block chain of
     size n<=12 (all interior-free posets there, by the prior census) and every
     maximal z;  lambda_z = e(Q-z)/e(Q) <= 1/3  =>  Q-z interior-free.
 X3  ledger face on the 27 cells (n<=10): lambda_a = 1/3, lambda_b = 2/3.
 X4  M-SUM corollary: A=empty, p(a,b)>=2/3  =>  NOT all p(a,y) >= 2/3 (y in U).
     (all-high needs M2 >= 2|U|(D+2e)/3 > C(|U|+1,2)e, impossible)
 X5  the twin corollary in the slice: two elements of U with equal down-set and
     up-set in R  =>  p = 1/2 (exact, on the n<=9 census).

Writes deskM_extra.json.
"""
import sys, json, time
from collections import Counter
from fractions import Fraction
from itertools import combinations

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M


def block_chains(n):
    """all block chains of size n: compositions of n into parts 1 and 3."""
    out = []

    def rec(rem, acc):
        if rem == 0:
            out.append(tuple(acc))
            return
        if rem >= 1:
            rec(rem - 1, acc + [1])
        if rem >= 3:
            rec(rem - 3, acc + [3])
    rec(n, [])
    res = []
    for comp in out:
        P = ()
        for b in comp:
            blk = (0,) if b == 1 else (0, 1, 0)     # B1 ; B3 = chain2 (+) pt
            P = M.ordinal_sum(P, blk)
        res.append(P)
    return res


def main():
    t0 = time.time()
    lv = M.levels_upto(9)
    out = {}

    # ---------------- X1: |B| = 1, A != empty
    X1 = dict(cases=0, pab=Counter(), max_pab="0")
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
                s = M.structure(P, n, a, b)
                if s["A"] and bin(s["B"]).count("1") == 1:
                    X1["cases"] += 1
                    v = Fraction(cnt[a * n + b], e)
                    X1["pab"][str(v)] += 1
                    if v > Fraction(X1["max_pab"]):
                        X1["max_pab"] = str(v)
    X1["pab"] = dict(X1["pab"])
    out["X1"] = X1
    print("X1", {k: (v if not isinstance(v, dict) else len(v)) for k, v in X1.items()}, flush=True)

    # ---------------- X2: K-CREATE-LOW on block chains n<=12
    X2 = dict(posets=0, deletions=0, low=0, low_bad=[], lam_hist=Counter(),
              good_low=0, create_examples=[])
    for n in range(3, 13):
        for P in block_chains(n):
            X2["posets"] += 1
            e, cnt = M.pmat(P, n)
            mx = M.maximal(P, n)
            for z in mx:
                Q = M._delete(P, n, z)
                ez, _ = M.pmat(Q, n - 1)
                lam = Fraction(ez, e)
                X2["deletions"] += 1
                X2["lam_hist"][str(lam)] += 1
                if lam <= Fraction(1, 3):
                    X2["low"] += 1
                    if not M.interior_free(Q, n - 1):
                        X2["low_bad"].append((n, list(P), z, str(lam)))
                    else:
                        X2["good_low"] += 1
                else:
                    if not M.interior_free(Q, n - 1):
                        if len(X2["create_examples"]) < 6:
                            X2["create_examples"].append(
                                (n, list(P), z, str(lam), M.is_chain(Q, n - 1)))
    X2["lam_hist"] = dict(X2["lam_hist"])
    out["X2"] = X2
    print("X2", {k: (v if not isinstance(v, (list, dict)) else len(v)) for k, v in X2.items()}, flush=True)

    # ---------------- X3: ledger on the 27 cells
    X3 = dict(cells=0, lam_a_third=0, lam_b_two_thirds=0, qa_good=0, qb_good=0, bad=[])
    for fn in ("deskM_scan_n9.json", "deskM_scan_n10.json"):
        d = M.load(fn)
        for cell in d["cells"]:
            P = tuple(cell["down"])
            n = cell["n"]
            a, b = cell["a"], cell["b"]
            e, cnt = M.pmat(P, n)
            Qa = M._delete(P, n, a)
            Qb = M._delete(P, n, b)
            ea, _ = M.pmat(Qa, n - 1)
            eb, _ = M.pmat(Qb, n - 1)
            la, lb = Fraction(ea, e), Fraction(eb, e)
            X3["cells"] += 1
            if la == Fraction(1, 3):
                X3["lam_a_third"] += 1
            if lb == Fraction(2, 3):
                X3["lam_b_two_thirds"] += 1
            if M.interior_free(Qa, n - 1) or M.is_chain(Qa, n - 1):
                X3["qa_good"] += 1
            if M.interior_free(Qb, n - 1) or M.is_chain(Qb, n - 1):
                X3["qb_good"] += 1
            if la != Fraction(1, 3) or lb != Fraction(2, 3):
                X3["bad"].append((n, list(P), a, b, str(la), str(lb)))
    X3["bad"] = X3["bad"][:10]
    out["X3"] = X3
    print("X3", {k: (v if not isinstance(v, list) else len(v)) for k, v in X3.items()}, flush=True)

    # ---------------- X4: all-high (a,y) impossible; X5: twins in U
    X4 = dict(cases=0, all_high=0, all_low=0, mixed=0)
    X6 = dict(instances=0, bad=[], cases=0)
    X5 = dict(twin_pairs=0, bad=[], cases_with_twins=0)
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
            upP = [0] * n
            for w in range(n):
                for z in M.bits_of(P[w]):
                    upP[z] |= 1 << w
            for (a, b) in ((a0, b0), (b0, a0)):
                c = cnt[a * n + b]
                if 3 * c < 2 * e:
                    continue
                s = M.structure(P, n, a, b)
                if s["A"] != 0 or bin(s["U"]).count("1") < 1:
                    continue
                vals = [Fraction(cnt[a * n + y], e) for y in M.bits_of(s["U"])]
                X4["cases"] += 1
                if all(v >= Fraction(2, 3) for v in vals):
                    X4["all_high"] += 1
                elif all(v <= Fraction(1, 3) for v in vals):
                    X4["all_low"] += 1
                else:
                    X4["mixed"] += 1
                # X5 twins inside U
                ds = {}
                found = False
                for u in M.bits_of(s["U"]):
                    key = (P[u] & s["R"], upP[u] & s["R"])
                    if key in ds:
                        v = ds[key]
                        X5["twin_pairs"] += 1
                        if 2 * cnt[u * n + v] != e:
                            X5["bad"].append((n, list(P), u, v,
                                              str(Fraction(cnt[u * n + v], e))))
                        found = True
                    ds[key] = u
                if found:
                    X5["cases_with_twins"] += 1
                # X6: u maximal in R, u in U, down-set exactly I_a
                mxR = set(M.maximal(M.induced(P, [i for i in range(n) if i != a and i != b]),
                                    n - 2))
                keep2 = [i for i in range(n) if i != a and i != b]
                for u in M.bits_of(s["U"]):
                    if keep2.index(u) in mxR and (P[u] & s["R"]) == s["Ia"]:
                        X6["instances"] += 1
                        X6["cases"] += 1
                        v = Fraction(cnt[a * n + u], e)
                        X6.setdefault("pvals", Counter())[str(v)] += 1
                        if 2 * cnt[a * n + u] != e:
                            X6["bad"].append((n, list(P), a, b, u, str(v)))
    out["X4"] = X4
    out["X6"] = dict(instances=X6["instances"], bad=X6["bad"][:10],
                     pvals=dict(X6.get("pvals", {})))
    out["X5"] = dict(twin_pairs=X5["twin_pairs"], bad=X5["bad"][:10],
                     cases_with_twins=X5["cases_with_twins"])
    print("X4", X4, flush=True)
    print("X6", {k: (v if not isinstance(v, list) else len(v)) for k, v in X6.items()}, flush=True)
    print("X5", {k: (v if not isinstance(v, list) else len(v)) for k, v in X5.items()}, flush=True)

    out["elapsed_s"] = round(time.time() - t0, 1)
    M.save("deskM_extra.json", out)
    print("saved")


if __name__ == "__main__":
    main()

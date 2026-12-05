"""gapx_check1.py -- validate the product/shuffle formula against the shop DP,
then (a) print cross matrices for small mixed cases, (b) check Lemma X to a
larger total size, (c) report the tightest witnesses."""
import sys, os, json, itertools
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ideal_dp as ID
if len(ID.BITS_CACHE) < (1 << 14):
    ID.BITS_CACHE = [tuple(i for i in range(m.bit_length()) if (m >> i) & 1)
                     for m in range(1 << 14)]
from gapx_lib import (bc_from_comp, bc_down, bc_rank_laws, cross_probs,
                      interior_pairs, comps_13, count_13, describe, fmt_comp,
                      g_table, g)

OUT = os.path.dirname(os.path.abspath(__file__))

def dp_cross(compQ, compR):
    """cross probabilities from the shop ideal DP (independent face)."""
    from desk1_lib import disjoint_union, dp_faces
    P = disjoint_union(bc_down(compQ), bc_down(compR))
    q = sum(compQ); r = sum(compR); n = q + r
    f = ID.ideal_face2(P, n)
    tot = f["total"]; cnt = f["cnt"]
    return [[Fraction(cnt[x * n + (q + y)], tot) for y in range(r)] for x in range(q)], tot

def main():
    rep = {}

    # ---------- 1. formula vs shop DP, all block-chain pairs total <= 12 -------
    bad = 0; checked = 0; maxn = 12
    for total in range(2, maxn + 1):
        for q in range(1, total):
            r = total - q
            for cQ in comps_13(q):
                for cR in comps_13(r):
                    A, _, _ = cross_probs(cQ, cR)
                    B, tot = dp_cross(cQ, cR)
                    checked += 1
                    if A != B:
                        bad += 1
                        if bad <= 5:
                            print("MISMATCH", cQ, cR)
                            print(" formula", A)
                            print(" dp     ", B)
    print("formula-vs-DP: pairs=%d mismatches=%d (total<=%d)" % (checked, bad, maxn))
    rep["formula_vs_dp"] = dict(pairs=checked, mismatches=bad, max_total=maxn)

    # ---------- 2. cross matrices for small cases -----------------------------
    cases = [((3,), (1,1)), ((1,1), (3,)), ((3,), (3,)), ((1, 3), (3,)), ((3, 3), (1,1)),
             ((3,), (1, 3)), ((1, 3), (1, 3))]
    for cQ, cR in cases:
        M, q, r = cross_probs(cQ, cR)
        print("\nQ=%s (q=%d)  R=%s (r=%d)" % (fmt_comp(cQ), q, fmt_comp(cR), r))
        hdr = "        " + "".join("%-16s" % ("R:" + describe(cR, y)) for y in range(r))
        print(hdr)
        for x in range(q):
            print("%-8s" % ("Q:" + describe(cQ, x)) +
                  "".join("%-16s" % str(M[x][y]) for y in range(r)))
        ip = interior_pairs(M)
        print("  interior pairs:", [(describe(cQ, x), describe(cR, y), str(p)) for x, y, p in ip][:12])

    # ---------- 3. Lemma X exhaustive with the formula, total <= NMAX ---------
    NMAX = 15
    viol = []; pairs = 0; bysize = {}
    for total in range(2, NMAX + 1):
        cnt = 0
        for q in range(1, total):
            r = total - q
            for cQ in comps_13(q):
                for cR in comps_13(r):
                    M, _, _ = cross_probs(cQ, cR)
                    ip = interior_pairs(M)
                    pairs += 1; cnt += 1
                    allowed = (set((q, r)) == {1, 2})
                    if (len(ip) == 0) != allowed:
                        viol.append((q, r, cQ, cR, len(ip)))
        bysize[total] = cnt
    print("\nLemma X (formula face): pairs=%d violations=%d total<=%d" %
          (pairs, len(viol), NMAX))
    print("  pairs per total size:", bysize)
    rep["lemmaX_formula"] = dict(pairs=pairs, violations=len(viol),
                                max_total=NMAX, per_size=bysize,
                                bad=[str(v) for v in viol[:10]])

    # ---------- 4. tightest witnesses ----------------------------------------
    # for every mixed pair record the interior probability closest to a boundary
    worst = []   # (margin, total, q, r, cQ, cR, x, y, p)
    for total in range(2, NMAX + 1):
        for q in range(1, total):
            r = total - q
            for cQ in comps_13(q):
                for cR in comps_13(r):
                    M, _, _ = cross_probs(cQ, cR)
                    ip = interior_pairs(M)
                    if not ip:
                        continue
                    m = min(min(p - Fraction(1, 3), Fraction(2, 3) - p) for _, _, p in ip)
                    worst.append((m, total, q, r, cQ, cR))
    worst.sort()
    print("\ntightest 15 mixed configurations (smallest best-margin):")
    for m, total, q, r, cQ, cR in worst[:15]:
        print("  margin=%s total=%2d  %s  |  %s" % (m, total, fmt_comp(cQ), fmt_comp(cR)))
    rep["tightest"] = [dict(margin=str(m), total=t, q=q, r=r,
                            Q=fmt_comp(cQ), R=fmt_comp(cR))
                       for m, t, q, r, cQ, cR in worst[:15]]
    with open(os.path.join(OUT, "gapx_check1.json"), "w") as fh:
        json.dump(rep, fh, indent=2, default=str)
    print("\nWROTE gapx_check1.json")

if __name__ == "__main__":
    main()

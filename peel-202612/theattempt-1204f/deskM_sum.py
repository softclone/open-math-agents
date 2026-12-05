#!/usr/bin/env python3
"""deskM_sum.py -- M-SUM at full census strength (rho-distribution DP).

Face S2b.  For every A=empty orientation with p(a,b) >= 2/3 on the full n<=9
census (and the 9 cells at n=10), compute the rho-distribution exactly by a DP
over the ideal lattice (prefix DP + dual DP, no permutation enumeration), and
check the three identities

    sum_r dist[r] = e(R),
    sum_r r*dist[r] = e(R+a) - e(R) = D,
    sum_{y in U} p(a,y) = (sum_r C(r+1,2) dist[r]) / (D + 2 e(R)),

plus a DP-vs-brute-force cross-check on all cases with |R| <= 4.

Writes deskM_sum.json.
"""
import sys, json, time
from collections import Counter
from fractions import Fraction

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M
from deskM_faces import le_count_by_rho


def rho_dist(R, m, Ia_rel):
    full = (1 << m) - 1
    ids, lext, maxs, ups = M.ID.ideal_lattice(R, m)
    ids_q, lext_q, maxs_q, _ = M.ID.ideal_lattice(ups, m)
    g = {C: lext_q[C] for C in ids_q}
    I = Ia_rel
    if I == 0:
        return Counter({m: lext[full]})
    dist = Counter()
    for S in ids:
        C = full ^ S
        if (S & I) != I:
            continue
        t = 0
        for x in maxs[S]:
            if (I >> x) & 1:
                t += lext[S ^ (1 << x)]
        if t:
            dist[m - bin(S).count("1")] += t * g[C]
    return dist


def main():
    t0 = time.time()
    out = dict(checked=0, bad_e=[], bad_D=[], bad_sum=[], xcheck=0, xbad=[],
               spectra_small=Counter(), cells_n10=0, cells_n10_rho1=0)
    work = []
    lv = M.levels_upto(9)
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
                    continue
                keep = [i for i in range(n) if i != a and i != b]
                R = M.induced(P, keep)
                m = s["m"]
                idx = {v: k for k, v in enumerate(keep)}
                Ia_rel = 0
                for i in M.bits_of(s["Ia"]):
                    Ia_rel |= 1 << idx[i]
                work.append((n, P, a, b, R, m, Ia_rel, s, e, cnt, c))
    print("cases", len(work), flush=True)
    for (n, P, a, b, R, m, Ia_rel, s, e, cnt, c) in work:
        eR, _ = M.pmat(R, m)
        eQa, _ = M.pmat(tuple(R) + (Ia_rel,), m + 1)
        D = eQa - eR
        dist = rho_dist(R, m, Ia_rel)
        out["checked"] += 1
        if sum(dist.values()) != eR:
            out["bad_e"].append((n, list(P), a, b, sum(dist.values()), eR))
        if sum(r * f for r, f in dist.items()) != D:
            out["bad_D"].append((n, list(P), a, b, dist, D))
        M2 = sum(r * (r + 1) // 2 * f for r, f in dist.items())
        tot = sum(Fraction(cnt[a * n + y], e) for y in M.bits_of(s["U"]))
        if tot != Fraction(M2, D + 2 * eR):
            out["bad_sum"].append((n, list(P), a, b, str(tot),
                                   str(Fraction(M2, D + 2 * eR))))
        if m <= 4:
            bf = le_count_by_rho(R, m, Ia_rel)
            out["xcheck"] += 1
            if dict(bf) != dict(dist):
                out["xbad"].append((n, list(P), a, b, dict(bf), dict(dist)))
        if m <= 5:
            out["spectra_small"][str(sorted(dist.items()))] += 1
    # n=10 cells
    d10 = M.load("deskM_scan_n10.json")
    for cell in d10["cells"]:
        P = tuple(cell["down"])
        n = cell["n"]
        a, b = cell["a"], cell["b"]
        e, cnt = M.pmat(P, n)
        s = M.structure(P, n, a, b)
        keep = [i for i in range(n) if i != a and i != b]
        R = M.induced(P, keep)
        m = s["m"]
        idx = {v: k for k, v in enumerate(keep)}
        Ia_rel = 0
        for i in M.bits_of(s["Ia"]):
            Ia_rel |= 1 << idx[i]
        dist = rho_dist(R, m, Ia_rel)
        out["cells_n10"] += 1
        eR, _ = M.pmat(R, m)
        if set(dist.keys()) == {1} and sum(dist.values()) == eR:
            out["cells_n10_rho1"] += 1
        eQa, _ = M.pmat(tuple(R) + (Ia_rel,), m + 1)
        D = eQa - eR
        M2 = sum(r * (r + 1) // 2 * f for r, f in dist.items())
        tot = sum(Fraction(cnt[a * n + y], e) for y in M.bits_of(s["U"]))
        out["checked"] += 1
        if sum(dist.values()) != eR or sum(r * f for r, f in dist.items()) != D:
            out["bad_e"].append(("cell10", n, list(P), a, b))
        if tot != Fraction(M2, D + 2 * eR):
            out["bad_sum"].append(("cell10", n, list(P), a, b))
    out["spectra_small"] = dict(out["spectra_small"])
    out["bad_e"] = out["bad_e"][:10]
    out["bad_D"] = out["bad_D"][:10]
    out["bad_sum"] = out["bad_sum"][:10]
    out["xbad"] = out["xbad"][:10]
    out["elapsed_s"] = round(time.time() - t0, 1)
    M.save("deskM_sum.json", out)
    print(json.dumps({k: (v if not isinstance(v, dict) else len(v))
                      for k, v in out.items()}, default=str)[:1500])


if __name__ == "__main__":
    main()

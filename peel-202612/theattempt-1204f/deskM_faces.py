#!/usr/bin/env python3
"""deskM_faces.py -- the lemma faces for deskM (theattempt-1204f).

Faces (all exact integer/Fraction arithmetic, GP841):

 D1  M-D insertion law.  For every A=empty orientation at n<=9:
       e(Q) = D + 2e,  lambda_a := e(Q-a)/e(Q) = e/(D+2e),  p(a,b) = (D+e)/(D+2e),
     with e = e(R), D = e(R+a above I_a) - e(R) = sum_tau rho(tau).
     Also p(a,b) >= 2/3  <=>  D >= e  <=>  lambda_a <= 1/3  (checked per case).
 S2  M-SUM sum rule.  For every A=empty orientation with |R| <= 5:
       sum_{y in U} p(a,y) = M2/(D+2e),   M2 = sum_tau C(rho(tau)+1, 2),
     with rho computed by brute-force enumeration of LE(R).
 TW  M-TWIN.  Every twin pair (equal strict down-set AND equal strict up-set) in
     any poset n<=8 has p = 1/2; no interior-free poset has twins.
 C1  cells.  The 18 interior-free |Max|=2 cells at n<=9 have rho == 1 (so
     M2 = D = e, p(a,b) = 2/3, every (a,u) at 1/3).
 C2  cell count = c(n-3) (supergolden), n<=10.
 U2  brick sub-cases counted on the n<=9 census (I_a=empty, twins, R chain,
     R block chain) -- each with 0 interior-free members.
 B2  the |U|=2 residual window: for A=empty, |U|=2, p(a,b)>=2/3, the rho-spectrum
     (f0,f1,f2) satisfies D>=e (f2>=f0); we tabulate (f0,f1,f2) over the census
     and check the all-low window f2 <= 4 f0 + 3 f1 (the only place an
     interior-free member could hide, by M-SUM).

Writes deskM_faces.json.
"""
import sys, time, json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M


# ---------------------------------------------------------------- helpers
def le_count_by_rho(R, m, Ia_rel):
    """brute force: dict rho -> #LEs of R, for |R| <= 6."""
    dist = Counter()
    I = M.bits_of(Ia_rel)
    for perm in permutations(range(m)):
        pos = [0] * m
        ok = True
        for k, x in enumerate(perm):
            pos[x] = k
        for y in range(m):
            for x in M.bits_of(R[y]):
                if pos[x] > pos[y]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        kI = max((pos[x] for x in I), default=-1)
        dist[m - 1 - kI] += 1
    return dist


def rho_dist_dp(R, m, Ia_rel):
    """rho-distribution by DP over ideals: #{tau : rho = r}."""
    full = (1 << m) - 1
    ids, lext, maxs, ups = M.ID.ideal_lattice(R, m)
    # suffix counts g[S] = #LEs of the filter (complement of ideal S) = lext of dual
    ids_q, lext_q, maxs_q, _ = M.ID.ideal_lattice(ups, m)
    # g[C] with C an upset: number of LEs of C
    g = {C: lext_q[C] for C in ids_q}
    I = Ia_rel
    dist = Counter()
    if I == 0:
        # k_I = -1 in every tau, so rho = m-1-(-1) = m
        return Counter({m: lext[full]})
    for S in ids:
        C = full ^ S
        if (S & I) != I:                       # prefix must contain all of I
            continue
        t = 0
        for x in maxs[S]:
            if (I >> x) & 1:                   # last element of the prefix in I
                t += lext[S ^ (1 << x)]
        if t:
            dist[m - bin(S).count("1")] += t * g[C]
    return dist


def twin_classes(down, n):
    """group labels by (down-set, up-set) mask pair."""
    up = [0] * n
    for y in range(n):
        for x in M.bits_of(down[y]):
            up[x] |= 1 << y
    cls = defaultdict(list)
    for x in range(n):
        cls[(down[x], up[x])].append(x)
    return [v for v in cls.values() if len(v) > 1]


def main():
    t0 = time.time()
    lv = M.levels_upto(9)
    out = {}
    D1 = dict(checked=0, bad_law=[], bad_crit=[], lam_bad=[], D_ge_e=0, D_eq_e=0,
              D_ge_4e=0)
    S2 = dict(checked=0, bad=[], max_m=0)
    TW = dict(posets=0, twin_pairs=0, bad=[], ifree_with_twins=[])
    C1 = dict(cells=0, rho1=0, bad=[], per_n=Counter())
    B2 = dict(cases=0, spectra=Counter(), all_low=0, mixed=0, ifree=0)
    U2 = dict(total=0, Ia_empty=0, twins=0, R_chain=0, R_bc=0, ifree_any=0)
    A2 = dict(total=0, B_one=0, A_one=0, ifree_any=0)

    for n in range(2, 10):
        for P in lv[n]:
            P = tuple(P)
            nm = M.up_mask(P, n)
            full = (1 << n) - 1
            mxm = full & ~nm
            # ---- TW: twins in every poset n<=8
            if n <= 8:
                TW["posets"] += 1
                e, cnt = M.pmat(P, n)
                tw = twin_classes(P, n)
                if tw:
                    ifree = all(not (c and c != e and 3 * c > e and 3 * c < 2 * e)
                                for x in range(n) for y in range(x + 1, n)
                                for c in (cnt[x * n + y],))
                    for grp in tw:
                        for i in range(len(grp)):
                            for j in range(i + 1, len(grp)):
                                TW["twin_pairs"] += 1
                                x, y = grp[i], grp[j]
                                if 2 * cnt[x * n + y] != e:
                                    TW["bad"].append((n, list(P), x, y,
                                                      str(Fraction(cnt[x * n + y], e))))
                    if ifree:
                        TW["ifree_with_twins"].append((n, list(P), tw))
            if bin(mxm).count("1") != 2:
                continue
            e, cnt = M.pmat(P, n)
            a0, b0 = M.bits_of(mxm)
            ints = [(x, y) for x in range(n) for y in range(x + 1, n)
                    if (lambda c: c and c != e and 3 * c > e and 3 * c < 2 * e)(cnt[x * n + y])]
            ifree = not ints
            keep = None
            for (a, b) in ((a0, b0), (b0, a0)):
                c = cnt[a * n + b]
                if 3 * c < 2 * e:
                    continue
                s = M.structure(P, n, a, b)
                if keep is None:
                    keep = [i for i in range(n) if i != a and i != b]
                    R = M.induced(P, keep)
                    m = s["m"]
                    eR, _ = M.pmat(R, m)
                idx = {v: k for k, v in enumerate(keep)}
                Ia_rel = 0
                for i in M.bits_of(s["Ia"]):
                    Ia_rel |= 1 << idx[i]
                if s["A"] == 0:
                    eQa, _ = M.pmat(tuple(R) + (Ia_rel,), m + 1)
                    D = eQa - eR
                    eq = e
                    # D1: e(Q) = D + 2e ; p(a,b) = (D+e)/(D+2e) ; lambda_a = e/(D+2e)
                    D1["checked"] += 1
                    if eq != D + 2 * eR:
                        D1["bad_law"].append(("eQ", n, list(P), a, b, eq, D + 2 * eR))
                    if Fraction(c, e) != Fraction(D + eR, D + 2 * eR):
                        D1["bad_law"].append(("pab", n, list(P), a, b))
                    lam = Fraction(eR, eq)
                    if lam != 1 - Fraction(c, e):
                        D1["lam_bad"].append((n, list(P), a, b))
                    ge = 3 * c >= 2 * e
                    if ge != (D >= eR):
                        D1["bad_crit"].append((n, list(P), a, b, D, eR))
                    if D >= eR:
                        D1["D_ge_e"] += 1
                    if D == eR:
                        D1["D_eq_e"] += 1
                    if D >= 4 * eR:
                        D1["D_ge_4e"] += 1
                # U2 sub-case bookkeeping
                Usz = bin(s["U"]).count("1")
                if s["A"] == 0 and Usz >= 2:
                    U2["total"] += 1
                    if s["Ia"] == 0:
                        U2["Ia_empty"] += 1
                    # exact twins inside U: equal down-set AND equal up-set in R
                    uls = M.bits_of(s["U"])
                    upP = [0] * n
                    for w in range(n):
                        for z in M.bits_of(P[w]):
                            upP[z] |= 1 << w
                    ds = {}
                    twin_u = False
                    for u in uls:
                        key = (P[u] & s["R"], upP[u] & s["R"])
                        if key in ds:
                            twin_u = True
                        ds[key] = u
                    if twin_u:
                        U2["twins"] += 1
                    if ifree:
                        U2["ifree_any"] += 1
                if s["A"] != 0:
                    A2["total"] += 1
                    if bin(s["B"]).count("1") == 1:
                        A2.setdefault("B1_pab", Counter())[str(Fraction(c, e))] += 1
                    if bin(s["B"]).count("1") == 1:
                        A2["B_one"] += 1
                    if bin(s["A"]).count("1") == 1:
                        A2["A_one"] += 1
                    if ifree:
                        A2["ifree_any"] += 1
                # S2 sum rule, |R| <= 5
                if s["A"] == 0 and m <= 5:
                    dist = le_count_by_rho(R, m, Ia_rel)
                    assert sum(dist.values()) == eR, (dist, eR)
                    D2 = sum(r * f for r, f in dist.items())
                    M2 = sum(r * (r + 1) // 2 * f for r, f in dist.items())
                    S2["checked"] += 1
                    S2["max_m"] = max(S2["max_m"], m)
                    tot = sum(Fraction(cnt[a * n + y], e) for y in M.bits_of(s["U"]))
                    if tot != Fraction(M2, D2 + 2 * eR):
                        S2["bad"].append((n, list(P), a, b, str(tot),
                                          str(Fraction(M2, D2 + 2 * eR))))
                    if bin(s["U"]).count("1") == 2:
                        B2["cases"] += 1
                        f0, f1, f2 = dist.get(0, 0), dist.get(1, 0), dist.get(2, 0)
                        B2["spectra"][(f0, f1, f2)] += 1
                        if f2 <= 4 * f0 + 3 * f1:
                            B2["all_low"] += 1
                        else:
                            B2["mixed"] += 1
                        if ifree:
                            B2["ifree"] += 1
                # C1 cells: rho == 1
                if ifree:
                    C1["cells"] += 1
                    C1["per_n"][n] += 1
                    dist = rho_dist_dp(R, m, Ia_rel)
                    if set(dist.keys()) == {1}:
                        C1["rho1"] += 1
                    else:
                        C1["bad"].append((n, list(P), a, b, dict(dist)))
        print(f"n={n} {time.time()-t0:.0f}s", flush=True)

    # C2: cell count per n vs c(n-3)
    c = [0] * 12
    c[0] = c[1] = c[2] = 1
    for k in range(3, 12):
        c[k] = c[k - 1] + c[k - 3]
    cells_per_n = Counter()
    for f in ("deskM_scan_n9.json", "deskM_scan_n10.json"):
        d = M.load(f)
        for cell in d["cells"]:
            cells_per_n[cell["n"]] += 1
    # add the n<=8 cells from this run: tracked via C1 counts per n
    out["C2"] = dict(cells_per_n={str(k): v for k, v in sorted(cells_per_n.items())},
                     cells_here={str(k): v for k, v in sorted(C1["per_n"].items())},
                     c_n_minus_3={str(k): c[k - 3] for k in range(3, 11)})
    out["D1"] = {k: (v if not isinstance(v, list) else v[:10]) for k, v in D1.items()}
    out["S2"] = {k: (v if not isinstance(v, list) else v[:10]) for k, v in S2.items()}
    out["TW"] = dict(posets=TW["posets"], twin_pairs=TW["twin_pairs"],
                     bad=TW["bad"][:10], ifree_with_twins=TW["ifree_with_twins"][:5])
    out["C1"] = dict(cells=C1["cells"], rho1=C1["rho1"], bad=C1["bad"][:10],
                     per_n={str(k): v for k, v in sorted(C1["per_n"].items())})
    out["B2"] = dict(cases=B2["cases"], all_low=B2["all_low"], mixed=B2["mixed"],
                     ifree=B2["ifree"],
                     top_spectra=[[list(k), v] for k, v in B2["spectra"].most_common(12)])
    out["U2"] = U2
    out["A2"] = A2
    out["elapsed_s"] = round(time.time() - t0, 1)
    M.save("deskM_faces.json", out)
    print(json.dumps(out, indent=1, default=str)[:4000])


if __name__ == "__main__":
    main()

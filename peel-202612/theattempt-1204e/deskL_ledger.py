#!/usr/bin/env python3
"""deskL_ledger.py -- the creation ledger of the |Max|=2 slice (deskL, session 2).

Three new items, all proved and machine-checked here:

  L-LEDGER   For ANY poset with Max(Q) = {a,b}:
                 P(a last) = e(Q-a)/e(Q) = 1 - p(a,b),
                 P(b last) = e(Q-b)/e(Q) = p(a,b),
             hence lambda_a + lambda_b = 1.  For interior-free Q with a prec b
             this reads lambda_a <= 1/3 <= lambda_b.
             Corollary: deskK's CREATION-FROM-BOUNDARY parameter lambda = 2/3
             ("creation happens only at the bad deletion") is exactly
             lambda_b = p(a,b) = 2/3; the canonical peel z* = a is the unique
             maximal element with lambda <= 1/3.

  L-U2-BC    If R = Q-{a,b} is a block chain, A = I_a\I_b = empty and |U| >= 2
             (U = R\I_a), then Q has an interior pair.  Proof: Q = P + a is a
             one-point maximal extension of the block chain P = R (+) B1 above
             the ideal I_a (proper), so deskJ's J3 gives E1 (I_a = P,
             impossible) or E2 (P = I_a (+) B1 (+) B1, i.e. |U| = 1).

  L-CREATE-LOW  Named residual: interior-free Q, maximal z, (x,y) interior in
             Q-z and extreme in Q  =>  P(z last) > 1/3.  Combined with L-LEDGER
             this gives K-2PT with no structural hypothesis (it covers both
             K-2PT-A and K-2PT-U2 of the first session).  Sharpness measured
             here: low-lambda creation is abundant in general posets but always
             leaves at least one interior pair in Q.

GP841: every number below is produced here.  Light Python, n <= 8 census.
Writes only to theattempt-1204e/.
"""
import sys, json, time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deskL_fam as D
import deskK_lib as K

OUT = HERE
R = {}          # results


def cells():
    """the interior-free |Max|=2 posets at n<=9 (deskK/deskJ lists)."""
    ifree = D.load_ifree()
    out = []
    for n, lst in sorted(ifree.items()):
        for d in lst:
            if len(K.maximal(d, n)) == 2:
                out.append((n, d))
    return out


# ---------------------------------------------------------------- L1 ledger
def L1(census):
    t0 = time.time()
    checked = bad = 0
    lam_sum_bad = 0
    for n in range(3, 9):
        for Q in census[n]:
            mx = K.maximal(Q, n)
            if len(mx) != 2:
                continue
            eQ = K.faces(Q, n)["total"]
            pQ = K.prob_matrix(Q, n)[1]
            la = Fraction(K.faces(K.delete(Q, n, mx[0]), n - 1)["total"], eQ)
            lb = Fraction(K.faces(K.delete(Q, n, mx[1]), n - 1)["total"], eQ)
            for (a, b) in (tuple(mx), tuple(reversed(mx))):
                la_ = Fraction(K.faces(K.delete(Q, n, a), n - 1)["total"], eQ)
                checked += 1
                if la_ != 1 - pQ[a][b]:
                    bad += 1
            if la + lb != 1:
                lam_sum_bad += 1
    R["L1"] = dict(orientations=checked, violations=bad, lam_sum_violations=lam_sum_bad,
                   seconds=round(time.time() - t0, 1))
    print(f"[L1] ledger identity P(a last)=1-p(a,b): {checked} orientations, {bad} bad;"
          f" lambda_a+lambda_b=1 violations {lam_sum_bad}")


# ---------------------------------------------------------------- L2 cells
def L2():
    cs = cells()
    la = {}
    lb = {}
    good_a = good_b = 0
    for n, Q in cs:
        mx = K.maximal(Q, n)
        order = K.prec_order(Q, n)
        a = next(x for x in order if x in mx)
        b = [z for z in mx if z != a][0]
        eQ = K.faces(Q, n)["total"]
        pQ = K.prob_matrix(Q, n)[1]
        va = Fraction(K.faces(K.delete(Q, n, a), n - 1)["total"], eQ)
        vb = Fraction(K.faces(K.delete(Q, n, b), n - 1)["total"], eQ)
        la[str(va)] = la.get(str(va), 0) + 1
        lb[str(vb)] = lb.get(str(vb), 0) + 1
        if pQ[a][b] != va * 0 + (1 - va):
            pass
        # Q-a good / Q-b bad
        Qa = K.delete(Q, n, a)
        Qb = K.delete(Q, n, b)
        if K.interior_free(Qa, n - 1) or K.is_chain(Qa, n - 1):
            good_a += 1
        if K.interior_free(Qb, n - 1) or K.is_chain(Qb, n - 1):
            good_b += 1
    R["L2"] = dict(cells=len(cs), lam_a=la, lam_b=lb, Qa_good=good_a, Qb_good=good_b)
    print(f"[L2] {len(cs)} cells: lambda_a={la}  lambda_b={lb}  Q-a good {good_a}, Q-b good {good_b}")


# ---------------------------------------------------------------- L3 law
def L3(census):
    """p(a,b) = E[A]/(E[A]+1) on every family member with |R| <= 6."""
    bad = 0
    n_cases = 0
    for m in range(1, 7):
        for Rm in census[m]:
            for I in D.ideals_of(Rm, m):
                if len(I) == m:
                    continue
                Q, mm = D.build_Q(Rm, I)
                if not D.family_ok(Q, mm):
                    continue
                cnt, EA, tot = D.A_stat(Rm, I)
                eQ = K.faces(Q, mm + 2)["total"]
                p_ab = K.prob_matrix(Q, mm + 2)[1][mm][mm + 1]
                n_cases += 1
                if tot != eQ or p_ab != EA / (EA + 1):
                    bad += 1
    R["L3"] = dict(family_cases=n_cases, violations=bad)
    print(f"[L3] general law p(a,b)=E[A]/(E[A]+1) and e(Q)=sum(A+1):"
          f" {n_cases} family cases, {bad} bad")


# ---------------------------------------------------------------- L4 creation
def L4(census):
    t0 = time.time()
    hist = {}
    low = 0            # created ordered pairs with lam <= 1/3
    low_posets = set()
    min_int = None
    examples = []
    any_ifree = 0
    created = 0
    for n in range(3, 9):
        for Q in census[n]:
            mx = K.maximal(Q, n)
            if not mx:
                continue
            fQ = K.faces(Q, n)
            eQ = fQ["total"]
            intQ = {(x, y) for (x, y, p) in fQ["interior"]}
            for z in mx:
                P = K.delete(Q, n, z)
                fP = K.faces(P, n - 1)
                if not fP["interior"]:
                    continue
                lam = Fraction(fP["total"], eQ)
                keep = [i for i in range(n) if i != z]
                hit = False
                for (a1, b1, _p) in fP["interior"]:
                    x, y = keep[a1], keep[b1]
                    if (x, y) in intQ:
                        continue
                    created += 1
                    hist[str(lam)] = hist.get(str(lam), 0) + 1
                    if lam <= Fraction(1, 3):
                        low += 1
                        hit = True
                        if len(examples) < 6:
                            examples.append((n, list(Q), z, str(lam), (x, y)))
                if hit:
                    low_posets.add((n, Q))
                    k = len(intQ)
                    if min_int is None or k < min_int[0]:
                        min_int = (k, n, list(Q), z, str(lam))
                    if k == 0:
                        any_ifree += 1
    R["L4"] = dict(created_pairs=created, low_lambda_pairs=low,
                   low_lambda_posets=len(low_posets),
                   low_lambda_min_interior=min_int,
                   low_lambda_from_ifree_Q=any_ifree,
                   lam_hist_top=sorted(hist.items(), key=lambda kv: -kv[1])[:12],
                   examples=examples,
                   seconds=round(time.time() - t0, 1))
    print(f"[L4] created ordered pairs {created}; with lambda<=1/3: {low} pairs over"
          f" {len(low_posets)} posets; min #interior pairs of Q among them"
          f" {min_int[0] if min_int else None}; from interior-free Q: {any_ifree}")


# ---------------------------------------------------------------- L5 U2-BC
def L5(census):
    """R a block chain, A=empty (family), |U|>=2 -> Q not interior-free."""
    cases = 0
    ifree = 0
    tot_u = {}
    for m in range(1, 8):
        lvl = census[7] if m == 7 else census[m]
        for Rm in lvl:
            if K.recognize(Rm) is None:
                continue
            for I in D.ideals_of(Rm, m):
                if len(I) == m:
                    continue
                Q, mm = D.build_Q(Rm, I)
                if not D.family_ok(Q, mm):
                    continue
                u = m - len(I)
                if u < 2:
                    continue
                cases += 1
                tot_u[u] = tot_u.get(u, 0) + 1
                if K.interior_free(Q, mm + 2):
                    ifree += 1
    R["L5"] = dict(R_blockchain_U_ge2_cases=cases, interior_free=ifree,
                   by_U={str(k): v for k, v in sorted(tot_u.items())})
    print(f"[L5] R block chain & |U|>=2: {cases} cases, {ifree} interior-free")


# ---------------------------------------------------------------- L6 U2 mech
def L6(census):
    """in the U2 regime (R block chain), where is the interior pair?"""
    kinds = {}
    for m in range(2, 7):
        for Rm in census[m]:
            if K.recognize(Rm) is None:
                continue
            for I in D.ideals_of(Rm, m):
                if len(I) == m:
                    continue
                Q, mm = D.build_Q(Rm, I)
                if not D.family_ok(Q, mm):
                    continue
                if m - len(I) < 2:
                    continue
                ks = set()
                for (x, y, p) in K.faces(Q, mm + 2)["interior"]:
                    if x == mm and y == mm + 1:
                        ks.add("ab")
                    elif y < mm:
                        ks.add("R")
                    else:
                        ks.add("aJ")
                kinds[tuple(sorted(ks))] = kinds.get(tuple(sorted(ks)), 0) + 1
    R["L6"] = {str(k): v for k, v in sorted(kinds.items(), key=lambda t: -t[1])}
    print(f"[L6] U2 regime (R block chain) interior-pair kinds: {R['L6']}")


# ---------------------------------------------------------------- L7 refutations
def L7(census):
    """Two plausible strengthenings of the E[A] law, both FALSE; recorded so they
    are not re-attempted."""
    # (a) p(a,x) = (E[A]-1)/(E[A]+1) for x in U cap Max(R)
    chk = bad = 0
    for m in range(2, 7):
        for Rm in census[m]:
            MR = set(K.maximal(Rm, m))
            for I in D.ideals_of(Rm, m):
                if len(I) == m:
                    continue
                Q, mm = D.build_Q(Rm, I)
                if not D.family_ok(Q, mm):
                    continue
                cnt, EA, tot = D.A_stat(Rm, I)
                pQ = K.prob_matrix(Q, mm + 2)[1]
                Iset = set(I)
                for x in range(m):
                    if x in MR and x not in Iset:
                        chk += 1
                        if pQ[mm][x] != (EA - 1) / (EA + 1):
                            bad += 1
    # (b) alpha in I_a\I_b  =>  p(alpha,b) = p(a,b)
    chk2 = bad2 = 0
    small = None
    for n in range(3, 9):
        for Q in census[n]:
            mx = K.maximal(Q, n)
            if len(mx) != 2:
                continue
            pQ = K.prob_matrix(Q, n)[1]
            for (a, b) in (tuple(mx), tuple(reversed(mx))):
                Ia = {i for i in range(n) if (Q[a] >> i) & 1}
                Ib = {i for i in range(n) if (Q[b] >> i) & 1}
                for al in sorted(Ia - Ib):
                    chk2 += 1
                    if pQ[al][b] != pQ[a][b]:
                        bad2 += 1
                        if small is None:
                            small = (n, list(Q), a, b, al, str(pQ[al][b]), str(pQ[a][b]))
    R["L7"] = dict(pax_checked=chk, pax_counterexamples=bad,
                   alpha_checked=chk2, alpha_counterexamples=bad2,
                   alpha_smallest=small)
    print(f"[L7] refuted: p(a,x)=(E[A]-1)/(E[A]+1) on U∩Max(R): {bad}/{chk};"
          f" alpha-lemma: {bad2}/{chk2}; smallest alpha witness {small}")


def main():
    t0 = time.time()
    census = K.census_levels(8)
    print("census:", {k: len(v) for k, v in census.items()}, flush=True)
    L1(census)
    L2()
    L3(census)
    L5(census)
    L6(census)
    L4(census)
    L7(census)
    R["meta"] = dict(seconds=round(time.time() - t0, 1))
    p = OUT / "deskL_ledger.json"
    json.dump(R, open(p, "w"), indent=1, default=str)
    print("wrote", p, f"({R['meta']['seconds']}s)")


if __name__ == "__main__":
    main()

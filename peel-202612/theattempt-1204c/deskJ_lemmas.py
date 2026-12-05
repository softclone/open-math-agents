#!/usr/bin/env python3
"""deskJ_lemmas.py -- stage 2: prove-and-verify faces for the point-append
induction.  All cheap (56 interior-free posets n<=9 + small extension boxes).

J1  chain-deletion lemma (repaired): interior-free Q, z maximal, Q-z a chain
    => Q = chain_{n+1} or chain_{n-2} (+) B3.  Direct j/(m+1) computation.
J3  interior-free extension grammar: P a block chain, Q=P+z interior-free
    => E1 (I=P) or E2 (P=I+B1+B1, Q=I+B3).  Uses SP Lemma 4.4 + cut counting.
H   heredity: claim (i) FALSE (B3-q); series heredity TRUE; canonical z* peel.
P   PEEL face: every interior-free Q n<=9 has a good maximal deletion.
"""
import sys, time, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204c")
import deskJ_lib as J
import desk3_orbit as O

t0 = time.time()
ifree = {int(k): [tuple(P) for P in v]
         for k, v in json.load(open(J.OUT / "deskJ_ifree.json")).items()}
res = {}

# ---------------------------------------------------------------- J1
# (a) formula face: p(z, y_j) = j/(m+1) in {z} ⊔ chain_m, DP vs formula
formula_bad = []
for m in range(0, 9):
    Q = J.L.disjoint_union(J.chain(1), J.chain(m))   # z=label0, chain labels 1..m
    n = m + 1
    total, p = J.prob_matrix(Q, n)
    z = 0                      # the free point
    for j in range(1, m + 1):
        if p[z][j] != Fraction(j, m + 1):
            formula_bad.append((m, j, str(p[z][j])))
# (b) allowed-m face: interior-free {z}⊔chain_m iff m in {0,2}, m up to 200
allowed = [m for m in range(0, 201) if J.J1_allowed_m(m)]
# (c) lemma on every interior-free Q n<=9, every maximal z with Q-z a chain
j1_cases, j1_bad = [], []
for n in range(1, 10):
    for Q in ifree[n]:
        for z in J.maximal(Q, n):
            P = J.delete(Q, n, z)
            if J.is_chain(P, n - 1):
                comp = J.recognize(Q)
                ok = (comp == [1] * n) or (n >= 3 and comp == [1] * (n - 3) + [3])
                j1_cases.append({"n": n, "z": z, "comp": comp, "ok": ok})
                if not ok:
                    j1_bad.append((n, Q, z, comp))
# (d) FULL-census converse face: every poset Q n<=9 (any, not just int-free)
# with a maximal z and Q-z a chain is I ⊕ (point ⊔ chain_m); check
# interior-free(Q) iff m in {0,2}.  m recovered as #incomparable-to-z.
levels = J.all_posets(8)
levels[9] = J.load_level(J.BINS / "desk3-level9-reps.bin", 9)
conv = {"checked": 0, "bad": [], "iforms": {}}
for n in range(2, 10):
    cnt_if = 0
    for Q in levels[n]:
        up = J.up_masks(Q, n)
        mx = [x for x in range(n) if up[x] == 0]
        for z in mx:
            P = J.delete(Q, n, z)
            if not J.is_chain(P, n - 1):
                continue
            m = (n - 1) - bin(Q[z]).count("1")   # incomparables to z = |J|
            ifr = J.interior_free(Q, n)
            conv["checked"] += 1
            if ifr != (m in (0, 2)):
                conv["bad"].append((n, Q, z, m, ifr))
            if ifr:
                cnt_if += 1
    conv["iforms"][str(n)] = cnt_if
res["J1"] = {"formula_mismatches": formula_bad, "allowed_m_0_200": allowed,
             "cases_on_ifree": len(j1_cases), "violations": j1_bad,
             "full_census_converse": conv}
print(f"[J1] formula bad={len(formula_bad)} allowed_m={allowed} "
      f"ifree-cases={len(j1_cases)} viol={len(j1_bad)} "
      f"converse checked={conv['checked']} bad={len(conv['bad'])}", flush=True)

# ---------------------------------------------------------------- J3
# every block chain P size 1..8, every ideal I, Q = P+z maximal above I:
# interior-free(Q) iff E1 (I=P) or E2 (suffix = two B1 blocks).
import peel_structure as PS
j3 = {"by_n": {}, "violations": [], "cut_violations": []}
for pn in range(1, 9):
    comps = list(PS.compositions_13(pn))
    tot = ifr_cnt = e1 = e2 = 0
    for comp in comps:
        comp = list(comp)
        P = J.block_chain(comp)
        full = (1 << pn) - 1
        for I in O.ideal_masks(P, pn):
            Q = O.make_child(P, pn, I, 0)
            n = pn + 1
            ifr = J.interior_free(Q, n)
            # E1: I = P.  E2: I a block-prefix and suffix = [1,1]
            isE1 = (I == full)
            # detect block-prefix + suffix [1,1] from comp and |I|
            k = bin(I).count("1")
            isE2 = False
            if k <= pn - 2:
                # prefix sizes: cumulative block sizes
                cum = 0; pref = None
                for bi, b in enumerate(comp):
                    if cum == k:
                        pref = bi; break
                    cum += b
                if pref is not None and comp[pref:] == [1, 1]:
                    # I must equal the exact prefix mask (labels are bottom-up)
                    isE2 = (I == (1 << k) - 1)
            tot += 1
            if ifr:
                ifr_cnt += 1
                if isE1: e1 += 1
                elif isE2: e2 += 1
                else: j3["violations"].append((pn, comp, I))
            else:
                if isE1 or isE2:
                    j3["violations"].append(("missing", pn, comp, I))
    j3["by_n"][str(pn)] = {"P_size": pn, "extensions": tot, "interior_free": ifr_cnt,
                          "E1": e1, "E2": e2}
# cut-case face (Case B): P = X ⊕ B3 ⊕ R, I = X ⊕ I0, I0 proper nonempty ideal
# of B3; Q must have an interior pair.  |X|+|R| <= 5, all block chains X,R.
cut_checked = 0
B3 = J.L.B3
I0s = {"r": 0b100, "p": 0b001, "pr": 0b101, "pq": 0b011}
for xn in range(0, 6):
    for Xc in PS.compositions_13(xn):
        X = J.block_chain(Xc)
        for rn in range(0, 6 - xn):
            for Rc in PS.compositions_13(rn):
                R = J.block_chain(Rc)
                P = J.ordinal_sum(J.ordinal_sum(X, B3), R)
                pn = len(P)
                xoff = xn
                for name, I0 in I0s.items():
                    I = ((I0 << xoff) | ((1 << xn) - 1))
                    Q = O.make_child(P, pn, I, 0)
                    f = J.faces(Q, pn + 1)
                    cut_checked += 1
                    if len(f["interior"]) == 0:
                        j3["cut_violations"].append((Xc, Rc, name))
res["J3"] = {"grammar": j3, "cut_cases_checked": cut_checked}
print(f"[J3] extensions viol={len(j3['violations'])} cut checked={cut_checked} "
      f"cut viol={len(j3['cut_violations'])}", flush=True)
print(json.dumps(j3["by_n"], indent=0), flush=True)

# ---------------------------------------------------------------- heredity
H = {"claim_i_counterexamples": [], "claim_i_checked": 0,
     "series_max1_checked": 0, "series_max1_bad": [],
     "zstar_checked": 0, "zstar_bad": [], "zstar_not_D2": [],
     "F1_not_total": []}
for n in range(1, 10):
    for Q in ifree[n]:
        mx = J.maximal(Q, n)
        for z in mx:
            P = J.delete(Q, n, z)
            H["claim_i_checked"] += 1
            if not J.interior_free(P, n - 1):
                f = J.faces(P, n - 1)
                H["claim_i_counterexamples"].append(
                    {"n": n, "comp": J.recognize(Q), "z": z,
                     "deleted_comp": J.recognize(P),
                     "interior": [(a, b, str(p)) for a, b, p in f["interior"]]})
        if len(mx) == 1:
            z = mx[0]
            P = J.delete(Q, n, z)
            H["series_max1_checked"] += 1
            if not J.interior_free(P, n - 1):
                H["series_max1_bad"].append((n, Q))
        if len(mx) >= 2:
            ol = J.prec_order(Q, n)
            if ol is None:
                H["F1_not_total"].append((n, Q)); continue
            zs = J.canonical_zstar(Q, n)
            P = J.delete(Q, n, zs)
            good = J.interior_free(P, n - 1) or J.is_chain(P, n - 1)
            H["zstar_checked"] += 1
            if not good:
                H["zstar_bad"].append((n, Q, zs))
            # D2 canonical (label-independent): z* must be the UNIQUE maximal
            # element whose deletion is interior-free-or-chain.
            goods = []
            for zz in mx:
                PP = J.delete(Q, n, zz)
                if J.interior_free(PP, n - 1) or J.is_chain(PP, n - 1):
                    goods.append(zz)
            if len(goods) != 1 or goods[0] != zs:
                H["zstar_not_D2"].append((n, J.recognize(Q), zs, goods))
res["heredity"] = H
print(f"[H] claim(i) checked={H['claim_i_checked']} "
      f"counterexamples={len(H['claim_i_counterexamples'])} "
      f"series-max1 bad={len(H['series_max1_bad'])} "
      f"zstar checked={H['zstar_checked']} bad={len(H['zstar_bad'])} "
      f"notD2={len(H['zstar_not_D2'])} F1bad={len(H['F1_not_total'])}", flush=True)
print("[H] smallest claim-(i) counterexamples:",
      json.dumps(H["claim_i_counterexamples"][:3]), flush=True)

# ---------------------------------------------------------------- PEEL
PEEL = {"checked": 0, "no_good": [], "good_count_hist": {},
        "literal_lemma_counterexamples": []}
for n in range(1, 10):
    for Q in ifree[n]:
        mx = J.maximal(Q, n)
        goods = []
        for z in mx:
            P = J.delete(Q, n, z)
            if J.interior_free(P, n - 1) or J.is_chain(P, n - 1):
                goods.append(z)
        PEEL["checked"] += 1
        h = str(len(goods))
        PEEL["good_count_hist"][h] = PEEL["good_count_hist"].get(h, 0) + 1
        if not goods:
            PEEL["no_good"].append((n, Q))
        # literal brief lemma: Q-z chain & |Max|>=2 but Q not a chain
        if len(mx) >= 2:
            for z in mx:
                P = J.delete(Q, n, z)
                if J.is_chain(P, n - 1) and not J.is_chain(Q, n):
                    PEEL["literal_lemma_counterexamples"].append(
                        {"n": n, "comp": J.recognize(Q), "z": z})
res["PEEL"] = PEEL
print(f"[PEEL] checked={PEEL['checked']} no_good={len(PEEL['no_good'])} "
      f"hist={PEEL['good_count_hist']} "
      f"literal-lemma cex={len(PEEL['literal_lemma_counterexamples'])}", flush=True)

res["seconds"] = round(time.time() - t0, 1)
J.save("deskJ_results.json", res)
print(f"[lemmas] done {res['seconds']}s -> deskJ_results.json", flush=True)

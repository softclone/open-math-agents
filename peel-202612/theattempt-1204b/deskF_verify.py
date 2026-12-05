#!/usr/bin/env python3
"""deskF_verify.py -- exhaustive verification faces for the deskF forward attack.

Faces:
  F1-a  triangle-freeness of the 2/3-tournament on ALL unlabeled posets n<=N
        (non-vacuous: includes posets WITH interior pairs).
  F1-b  interior-free => prec is a total order + linear extension; census of
        interior-free posets (expect: chains + block chains only).
  F1-c  interior-free => |Aut|=1 (brute force, n<=8).
  F-q   general minimal-element sandwich q_m <= p(m,m') <= 1-q_{m'} on ALL
        posets n<=8; interior-free sharpening q_{m'} <= 1/3 for non-first mins.
  F-AP  B3 cross-probability arithmetic progression (formula face, total<=12).
  F-adj tight block chains n<=12: every prec-adjacent incomparable pair is fair
        at exactly 2/3.
  F-sand fair-pair sandwich on all tight posets n<=12 (block-chain family).

Usage: python deskF_verify.py <stage>   stage in {census8, census9, bcfaces, all}
Results appended to deskF_verify_results.json.  GP841: all numbers computed.
"""
import sys, json, time
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204b")
import peel_memo as PM
import desk1_lib as L
import deskF_lib as F

OUT = "C:/Users/user/shop4/data/theattempt-1204b/deskF_verify_results.json"


def load():
    try:
        with open(OUT) as fh:
            return json.load(fh)
    except Exception:
        return {}


def save(d):
    with open(OUT, "w") as fh:
        json.dump(d, fh, indent=1, default=str)


def census_stage(nmax, tag):
    res = load()
    t0 = time.time()
    stats = {}
    viol = {"F1a_cycle": [], "F1b_not_total": [], "F1b_not_LE": [],
            "F1c_aut": [], "Fq_general": [], "Fq_sharp": [],
            "interior_free_not_chain_or_bc": []}
    n_interior_free = 0
    n_tight = 0
    triples_checked = 0
    for n in range(3, nmax + 1):
        classes = PM.gen_unlabeled(n)
        cnt_n = 0
        if_n = 0
        tight_n = 0
        for cf, rep in classes.items():
            cnt_n += 1
            total, p = F.prob_matrix(rep, n)
            f = F.faces(rep, n)
            lt = F.comparable(rep, n)
            prec = F.build_prec(rep, n, p)
            # F1-a: no directed 3-cycle in -> (all triples, any poset)
            for x in range(n):
                for y in range(n):
                    if not prec[x][y]:
                        continue
                    for z in range(n):
                        if prec[y][z] and prec[z][x]:
                            viol["F1a_cycle"].append((n, list(rep), x, y, z))
            triples_checked += n * (n - 1) * (n - 2)
            itf = F.interior_free(f)
            if f["tight"]:
                tight_n += 1
            if itf:
                if_n += 1
                n_interior_free += 1
                ok, msg = F.is_total_order(prec, n)
                if not ok:
                    viol["F1b_not_total"].append((n, list(rep), msg))
                if not F.is_linear_extension(prec, rep, n):
                    viol["F1b_not_LE"].append((n, list(rep)))
                blocks = L.recognize_blocks(rep)
                is_chain = all(lt[x][y] or lt[y][x]
                               for x in range(n) for y in range(x + 1, n))
                if blocks is None and not is_chain:
                    viol["interior_free_not_chain_or_bc"].append((n, list(rep)))
                if n <= 8:
                    a = F.aut_count_brute(rep, n)
                    if a != 1:
                        viol["F1c_aut"].append((n, list(rep), a))
                    # F-q sharpening: non-prec-first minimal has q <= 1/3
                    ol = F.order_list(prec, n)
                    q = F.first_probs(rep, n)
                    mins = F.minimal_elements(rep, n)
                    for m in mins:
                        if ol is not None and m != ol[0] and q[m] > Fraction(1, 3):
                            viol["Fq_sharp"].append((n, list(rep), m, str(q[m])))
            # F-q general sandwich on ALL posets n<=8
            if n <= 8:
                mins = F.minimal_elements(rep, n)
                if len(mins) >= 2:
                    q = F.first_probs(rep, n)
                    for m in mins:
                        for m2 in mins:
                            if m == m2:
                                continue
                            if not (q[m] <= p[m][m2] <= 1 - q[m2]):
                                viol["Fq_general"].append(
                                    (n, list(rep), m, m2, str(q[m]),
                                     str(p[m][m2]), str(q[m2])))
        stats[n] = {"posets": cnt_n, "interior_free": if_n, "tight": tight_n}
        print(f"n={n}: posets={cnt_n} interior_free={if_n} tight={tight_n} "
              f"elapsed={time.time()-t0:.1f}s", flush=True)
    res[tag] = {"stats": stats, "violations": viol,
                "triples_checked_F1a": triples_checked,
                "n_interior_free_total": n_interior_free,
                "seconds": round(time.time() - t0, 1)}
    save(res)
    print(tag, "DONE", json.dumps({k: len(v) for k, v in viol.items()}))


def bc_faces():
    res = load()
    t0 = time.time()
    out = {}
    # F-adj + F-sand on all tight block chains n<=12
    n_adj_pairs = 0
    adj_bad = []
    sand_bad = []
    n_sand_checked = 0
    n_tight_bc = 0
    for n in range(3, 13):
        for comp in L_recognize_comps(n):
            d = L.block_chain(comp)
            total, p = F.prob_matrix(d, n)
            f = F.faces(d, n)
            assert f["tight"], (comp, "not tight")
            n_tight_bc += 1
            prec = F.build_prec(d, n, p)
            ol = F.order_list(prec, n)
            lt = F.comparable(d, n)
            # F-adj: adjacent incomparable pairs in prec are exactly 2/3
            for i in range(n - 1):
                x, y = ol[i], ol[i + 1]
                if not lt[x][y] and not lt[y][x]:
                    n_adj_pairs += 1
                    if p[x][y] != Fraction(2, 3):
                        adj_bad.append((comp, x, y, str(p[x][y])))
            # F-sand: fair pair (u,v) [p(u,v)=1/3], any w:
            #   v <_P w => p(w,u) <= 2/3 ; w <_P u => p(v,w) <= 2/3
            for (u, v, pv) in f["fair"]:
                if pv == Fraction(2, 3):
                    u, v = v, u   # normalize to p(u,v) = 1/3
                assert p[u][v] == Fraction(1, 3)
                for w in range(n):
                    if w == u or w == v:
                        continue
                    if lt[v][w]:
                        n_sand_checked += 1
                        if p[w][u] > Fraction(2, 3):
                            sand_bad.append((comp, u, v, w, str(p[w][u])))
                    if lt[w][u]:
                        n_sand_checked += 1
                        if p[v][w] > Fraction(2, 3):
                            sand_bad.append((comp, u, v, w, str(p[v][w])))
    out["Fadj"] = {"tight_bc_checked": n_tight_bc,
                   "adjacent_incomparable_pairs": n_adj_pairs,
                   "violations": adj_bad}
    out["Fsand"] = {"implications_checked": n_sand_checked,
                    "violations": sand_bad}
    # F-AP formula face: all BC pairs (Q,R) with R having a B3, total<=12
    ap_checked = 0
    ap_bad = []
    comps_by_size = {s: list(__import__("peel_structure").compositions_13(s))
                     for s in range(1, 12)}
    for q in range(1, 12):
        for r in range(1, 12):
            if q + r > 12:
                continue
            for cQ in comps_by_size[q]:
                for cR in comps_by_size[r]:
                    for biR, b in enumerate(cR):
                        if b != 3:
                            continue
                        rows = F.check_AP(cQ, cR, biR)
                        for (name, Mp, Mr, Mq, isAP) in rows:
                            ap_checked += 1
                            if not isAP:
                                ap_bad.append((cQ, cR, biR, name,
                                               str(Mp), str(Mr), str(Mq)))
    out["FAP"] = {"triples_checked": ap_checked, "violations": ap_bad}
    out["seconds"] = round(time.time() - t0, 1)
    res["bcfaces"] = out
    save(res)
    print("bcfaces DONE", json.dumps(
        {k: (len(v["violations"]) if isinstance(v, dict) and "violations" in v else v)
         for k, v in out.items()}, default=str))


def L_recognize_comps(n):
    import peel_structure as PS
    return [c for c in PS.compositions_13(n) if 3 in c]


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("census8", "all"):
        census_stage(8, "census8")
    if stage in ("census9", "all"):
        census_stage(9, "census9")
    if stage in ("bcfaces", "all"):
        bc_faces()

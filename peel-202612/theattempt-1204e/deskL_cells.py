#!/usr/bin/env python3
"""deskL_cells.py -- the |Max|=2 cell census (GP841).

L1: all interior-free |Max|=2 posets n<=9: full structure (a=prec-least maximal,
    I_a, I_b, A, B, C, R), and the K-2PT-STRUCT clauses with the CORRECT
    orientation (a = prec-least maximal = the one with p(a,b)>=2/3).
L2: K-2PT itself on those cells (R interior-free).
L3: near-miss scan: |Max|=2 posets where R has an interior pair; report the
    Q-interior count distribution (how far Q is from interior-free).
L4: A-emptiness scan: |Max|=2 posets with A != empty; are any interior-free?
"""
import sys, json, time
from fractions import Fraction
from collections import Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204e")
import deskL_lib as D
from deskL_lib import (maximal, downset, prob_matrix, comparables, faces,
                       interior_free, restrict, is_chain)

def cell_info(P, n):
    mx = maximal(P, n)
    a, b, pab = D.two_max_order(P, n)     # p(a,b) >= 1/2 ; interior-free => >=2/3
    Ia, Ib = downset(P, a), downset(P, b)
    R = sorted(set(range(n)) - {a, b})
    Rr = restrict(P, R)
    f = faces(P, n)
    return dict(a=a, b=b, pab=str(pab),
                Ia=sorted(Ia), Ib=sorted(Ib),
                A=sorted(Ia - Ib), B=sorted(Ib - Ia), C=sorted(Ia & Ib),
                R=R, R_ifree=interior_free(Rr, len(R)),
                R_chain=is_chain(Rr, len(R)),
                Q_nint=len(f["interior"]),
                Q_interior=f["interior"])

def main(nmax=9):
    lv = D.levels(nmax)
    out = {}
    # ---- L1/L2: cells
    cells = Counter()
    rows = []
    for n in range(2, nmax + 1):
        cnt = 0
        for P in lv[n]:
            if len(maximal(P, n)) != 2: continue
            if not interior_free(P, n): continue
            cnt += 1
            info = cell_info(tuple(P), n)
            rows.append(dict(n=n, P=list(P), **{k: v for k, v in info.items()
                                               if k != "Q_interior"}))
        cells[n] = cnt
    out["L1_cells_per_n"] = dict(cells)
    out["L1_rows"] = rows
    out["L1_flags"] = dict(
        total=len(rows),
        A_empty=sum(1 for r in rows if not r["A"]),
        B_empty=sum(1 for r in rows if not r["B"]),
        Ib_eq_R=sum(1 for r in rows if r["Ib"] == r["R"]),
        Ia_proper_Ib=sum(1 for r in rows if set(r["Ia"]) < set(r["Ib"])),
        R_ifree=sum(1 for r in rows if r["R_ifree"]),
        R_chain=sum(1 for r in rows if r["R_chain"]),
        pab_2_3=sum(1 for r in rows if r["pab"] == "2/3"),
    )

    # ---- L3: near-miss scan (|Max|=2, R has interior pair)
    dist = Counter()
    best = []
    for n in range(4, nmax + 1):
        for P in lv[n]:
            if len(maximal(P, n)) != 2: continue
            mx = maximal(P, n)
            a, b = mx
            R = [x for x in range(n) if x not in (a, b)]
            Rr = restrict(P, R)
            fir = faces(Rr, len(R))["interior"]
            if not fir: continue
            f = faces(P, n)
            k = len(f["interior"])
            dist[(n, k)] += 1
            if len(best) < 40:
                best.append(dict(n=n, P=list(P), a=a, b=b,
                                 pab=str(prob_matrix(P, n)[1][a][b]),
                                 n_int_Q=k, n_int_R=len(fir),
                                 R_interior=[[x, y, str(v)] for x, y, v in fir][:6]))
    out["L3_near_miss_dist"] = {f"{n}:{k}": v for (n, k), v in sorted(dist.items())}
    out["L3_best"] = sorted(best, key=lambda r: (r["n_int_Q"], r["n"]))[:12]

    # ---- L4: A-emptiness scan
    A_cnt = Counter(); A_ifree = Counter(); B_cnt = Counter()
    for n in range(2, nmax + 1):
        for P in lv[n]:
            mx = maximal(P, n)
            if len(mx) != 2: continue
            a, b = mx
            Ia, Ib = downset(P, a), downset(P, b)
            if Ia - Ib:
                A_cnt[n] += 1
                if interior_free(P, n): A_ifree[n] += 1
            if not (Ib - Ia):
                B_cnt[n] += 1
    out["L4_A_nonempty"] = dict(A_cnt)
    out["L4_A_nonempty_and_ifree"] = dict(A_ifree)
    out["L4_B_empty"] = dict(B_cnt)
    D.save("deskL_cells.json", out)
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ("L1_rows", "L3_best")}, indent=1))
    print("\nL1 rows:")
    for r in rows:
        print(r)
    print("\nL3 best:")
    for r in out["L3_best"][:8]:
        print(r)

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)

#!/usr/bin/env python3
"""deskL_check.py -- receipt checker: every number quoted in deskL-k2pt.md is
re-read from the JSON receipts (or recomputed) and asserted here.  GP841.

Run:  python deskL_check.py     -> prints PASS/FAIL per item, exit 1 on failure.
"""
import sys, json
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

def load(name):
    return json.load(open(HERE / name))

FAILS = []
def chk(label, cond, got=None):
    ok = bool(cond)
    print(("PASS " if ok else "FAIL ") + label + ("" if got is None else f"  [{got}]"))
    if not ok: FAILS.append(label)

def main():
    v = load("deskL_verify.json")
    chk("V1 two-slot exact: 985 checks 0 bad",
        v["V1"]["checked"] == 985 and v["V1"]["bad"] == 0, v["V1"]["checked"])
    chk("V2 one-slot exact: 5925 checks 0 bad",
        v["V2"]["checked"] == 5925 and v["V2"]["bad"] == 0, v["V2"]["checked"])
    chk("V3 2+2: 87794 configs 0 bad",
        v["V3_8"]["checked"] + v["V3_9"]["checked"] == 87794
        and v["V3_8"]["bad"] == 0 and v["V3_9"]["bad"] == 0,
        v["V3_8"]["checked"] + v["V3_9"]["checked"])
    chk("V4 cells: 18", len(v["V4"]) == 18, len(v["V4"]))
    chk("V4 all cells: A empty, Ib=R, U is top, R interior-free, p(a,b)=2/3",
        all((not r["A"]) and r["Ib_eq_R"] and r["U_is_top"] and r["R_ifree"]
            and r["pab"] == "2/3" for r in v["V4"]),
        sum(1 for r in v["V4"] if r["U_is_top"]))
    chk("V5 |R|<=6: 119109 triples, 24 interior-free, 0 fails",
        v["V5_6"]["triples"] == 119109 and v["V5_6"]["ifree"] == 24
        and v["V5_6"]["fails"] == {}, v["V5_6"]["triples"])
    w = load("deskL_v5_7.json")
    chk("V5 |R|<=7: 1444605 triples, 36 interior-free, 0 fails",
        w["triples"] == 1444605 and w["ifree"] == 36 and w["fails"] == {},
        w["triples"])

    f = load("deskL_faces.json")
    chk("F1 Q = I_a (+) B3 on all 18 cells",
        f["F1"]["cells"] == 18 and f["F1"]["bad"] == 0)
    chk("F2 U=empty: 2451 posets, max p=1/2, none interior-free",
        f["F2"]["empty_U_posets"] == 2451 and f["F2"]["max_p_ab"] == "1/2"
        and f["F2"]["empty_U_interior_free"] == 0)
    chk("F3 p(a,b)=2/3 vs structure: 45103 agree / 6 disagree",
        f["F3"]["agree"] == 45103 and f["F3"]["disagree"] == 6)
    chk("F5 Q-a good, Q-b bad: 18/18",
        f["F5"] == {"Qa_good=True,Qb_good=False": 18}, f["F5"])

    f2 = load("deskL_faces2.json")
    chk("F7 K-SLOT n<=9: 45601 nested, 0 viol, 4902 equality, 0 eq-viol",
        f2["F7"]["nested"] == 45601 and f2["F7"]["viol"] == 0
        and f2["F7"]["eq_cases"] == 4902 and f2["F7"]["eq_viol"] == 0)
    F6 = f2["F6"]
    want6 = {"|U|=0,Utop=False": (405, 0, 1), "|U|=1,Utop=False": (827, 0, 2),
             "|U|=1,Utop=True": (88, 12, 0), "|U|=2,Utop=False": (1304, 0, 1),
             "|U|=3,Utop=False": (1416, 0, 1), "|U|=4,Utop=False": (1222, 0, 1),
             "|U|=5,Utop=False": (797, 0, 2), "|U|=6,Utop=False": (318, 0, 2)}
    chk("F6 mechanism table exact",
        all(F6[k]["n"] == a and F6[k]["ifree"] == b and F6[k]["min_int"] == c
            for k, (a, b, c) in want6.items()), list(F6.keys()))
    chk("F8 U=empty ratio face: 405, 0 bad",
        f2["F8"]["checked"] == 405 and f2["F8"]["bad"] == 0)

    u = load("deskL_u1.json")
    chk("L-U1 exact law: 4870 checks 0 bad",
        u["checked"] == 4870 and u["bad"] == 0)
    chk("L-U1: 406 with p>=2/3, all q=1",
        u["p_ge_2_3"] == 406 and u["p_ge_2_3_with_q_1"] == 406)
    chk("L-U1: 406 cases with q=1", u["n_q_1"] == 406, u["n_q_1"])

    f3 = load("deskL_faces3.json")
    chk("F9 kinds 8 a / 7 straddle / 5 inside-U",
        f3["F9"].get("a-pair") == 8 and f3["F9"].get("R-pair:straddle") == 7
        and f3["F9"].get("R-pair:inside-U") == 5, f3["F9"])
    chk("F10 5057 triples, 1520 all-(a,y)-extreme, 729 with p>=2/3, max 7/8",
        f3["F10"]["triples"] == 5057 and f3["F10"]["all_a_ext"] == 1520
        and f3["F10"]["all_a_ext_p_ge"] == 729
        and f3["F10"]["max_pab_all_ext"] == "7/8")
    chk("F11 min #interior by |U| = 1,1,1,2,2",
        [f3["F11"][f"|U|={k}"]["min_int"] for k in (2, 3, 4, 5, 6)] == [1, 1, 1, 2, 2])
    chk("F12 L-U2-SERIES: 603 triples, 0 interior-free",
        f3["F12"]["checked"] == 603 and f3["F12"]["interior_free"] == 0,
        f3["F12"]["checked"])

    c = load("deskL_cells.json")
    fl = c["L1_flags"]
    chk("L1 flags: 18 cells, A empty 18, Ib=R 18, R interior-free 18, p=2/3 18",
        fl["total"] == 18 and fl["A_empty"] == 18 and fl["Ib_eq_R"] == 18
        and fl["R_ifree"] == 18 and fl["pab_2_3"] == 18)
    chk("L1 cells per n = 0,1,1,1,2,3,4,6 for n=2..9",
        [c["L1_cells_per_n"][str(n)] for n in range(2, 10)] == [0, 1, 1, 1, 2, 3, 4, 6],
        c["L1_cells_per_n"])

    p = load("deskL_probe.json")
    chk("P1 K-SLOT n<=7: 504 nested, 0 viol, 0 eq-viol",
        p["P1_kslot"]["n_Imax"] == 504 and p["P1_kslot"]["viol"] == 0
        and p["P1_kslot"]["eq_viol"] == 0)
    chk("P2 monotonicity: 25158 checks 0 viol",
        p["P2_mono"]["checks"] == 25158 and p["P2_mono"]["viol"] == 0)
    chk("P3 2+2: 640 configs, 47 all-extreme",
        p["P3_22"]["configs"] == 640 and p["P3_22"]["all_extreme"] == 47)

    # recount of |Max|=2 posets at n<=9 (must be 68120)
    import deskL_lib as D
    lv = D.levels(9)
    cnt = sum(1 for n in range(2, 10) for P in lv[n] if len(D.maximal(P, n)) == 2)
    chk("|Max|=2 census n<=9 = 68120", cnt == 68120, cnt)

    print()
    if FAILS:
        print("FAILED:", FAILS); sys.exit(1)
    print("ALL RECEIPT CHECKS PASS")

if __name__ == "__main__":
    main()

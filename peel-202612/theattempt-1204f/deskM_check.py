#!/usr/bin/env python3
"""deskM_check.py -- receipt checker for deskM-bricks.md (GP841).

Every number quoted in deskM-bricks.md is re-read from the JSON receipts in this
directory (or recomputed in-code) and asserted here.

Run:  python deskM_check.py    -> PASS/FAIL per item, exit 1 on failure.
"""
import sys, json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILS = []


def load(name):
    return json.load(open(HERE / name))


def chk(label, cond, got=None):
    ok = bool(cond)
    print(("PASS " if ok else "FAIL ") + label + ("" if got is None else f"  [{got}]"))
    if not ok:
        FAILS.append(label)


def main():
    # ---------------------------------------------------------------- §0/§7 census
    s9 = load("deskM_scan_n9.json")
    s10 = load("deskM_scan_n10.json")
    pr = load("deskM_probe.json")
    chk("S9: 183,231 posets scanned", s9["posets"] == 183231, s9["posets"])
    chk("S9: 60,877 |Max|=2", s9["two_max"] == 60877, s9["two_max"])
    chk("S9: 121,754 orientations", s9["orientations"] == 121754, s9["orientations"])
    chk("S9: brick A 0 violations", s9["brickA_viol"] == [])
    chk("S9: brick U2 0 violations", s9["brickU2_viol"] == [])
    chk("S9: 6 cells, 0 cell_bad", len(s9["cells"]) == 6 and s9["cell_bad"] == [],
        len(s9["cells"]))
    chk("S9: 4,897 A-non-empty orientations", s9["A_nonempty_orient"] == 4897)
    chk("S9: 27,755 U2-orientations", s9["U2_orient"] == 27755)
    chk("S9: D-law 28,073 0 bad", s9["Dlaw_checked"] == 28073 and s9["Dlaw_bad"] == [])
    chk("S9: min #interior = 1 (A and U2)", s9["A_nonempty_min_int"] == 1
        and s9["U2_min_int"] == 1)
    chk("S9: cells all p=2/3, U=1, R_ifree, R_bc, U_top",
        all(c["pab"] == "2/3" and bin(c["U"]).count("1") == 1 and c["R_ifree"]
            and c["R_bc"] and c["U_top"] and c["A"] == 0 for c in s9["cells"]))
    chk("S9: nested 6/6", s9["nested_check"]["nested"] == 6
        and s9["nested_check"]["bad"] == [])

    chk("S10: 2,567,284 posets scanned", s10["posets"] == 2567284, s10["posets"])
    chk("S10: 755,323 |Max|=2", s10["two_max"] == 755323, s10["two_max"])
    chk("S10: 1,510,646 orientations", s10["orientations"] == 1510646)
    chk("S10: brick A 0 violations", s10["brickA_viol"] == [])
    chk("S10: brick U2 0 violations", s10["brickU2_viol"] == [])
    chk("S10: 9 cells, 0 cell_bad", len(s10["cells"]) == 9 and s10["cell_bad"] == [],
        len(s10["cells"]))
    chk("S10: 72,664 A-non-empty orientations", s10["A_nonempty_orient"] == 72664)
    chk("S10: 343,328 U2-orientations", s10["U2_orient"] == 343328)
    chk("S10: D-law 345,373 0 bad", s10["Dlaw_checked"] == 345373
        and s10["Dlaw_bad"] == [])
    chk("S10: min #interior = 1 (A and U2)", s10["A_nonempty_min_int"] == 1
        and s10["U2_min_int"] == 1)
    chk("S10: cells all p=2/3, U=1, R_ifree, R_bc, U_top",
        all(c["pab"] == "2/3" and bin(c["U"]).count("1") == 1 and c["R_ifree"]
            and c["R_bc"] and c["U_top"] and c["A"] == 0 for c in s10["cells"]))
    chk("S10: nested 9/9", s10["nested_check"]["nested"] == 9
        and s10["nested_check"]["bad"] == [])

    chk("cumulative n<=10: 823,443 |Max|=2",
        pr["total_two_max"] + s10["two_max"] == 823443,
        pr["total_two_max"] + s10["two_max"])
    chk("cumulative n<=9 (probe): 68,120 |Max|=2", pr["total_two_max"] == 68120)
    chk("cumulative n<=10: A-non-empty 78,000",
        pr["A_nonempty"]["n"] + s10["A_nonempty_orient"] == 78000,
        pr["A_nonempty"]["n"] + s10["A_nonempty_orient"])
    chk("cumulative n<=10: U2 374,354",
        pr["A_empty_U2"]["n"] + s10["U2_orient"] == 374354,
        pr["A_empty_U2"]["n"] + s10["U2_orient"])
    chk("cumulative n<=10: 27 cells", len(pr["ifree_cells"]) + len(s10["cells"]) == 27,
        len(pr["ifree_cells"]) + len(s10["cells"]))
    chk("cumulative M-D checks 376,805",
        pr["law_D"]["checked"] + s10["Dlaw_checked"] == 376805,
        pr["law_D"]["checked"] + s10["Dlaw_checked"])
    chk("probe: 18 interior-free cells at n<=9, all p=2/3",
        len(pr["ifree_cells"]) == 18 and pr["numface_ifree_pab"] == {"2/3": 18})

    # ---------------------------------------------------------------- §2
    fc = load("deskM_faces.json")
    D1 = fc["D1"]
    chk("D1: 31,432 checks", D1["checked"] == 31432, D1["checked"])
    chk("D1: 0 bad (M-D.1, M-D.2, M-D.3)", D1["bad_law"] == [] and D1["bad_crit"] == []
        and D1["lam_bad"] == [])
    chk("D1: 902 with D = e", D1["D_eq_e"] == 902, D1["D_eq_e"])
    chk("D1: 8,273 with D >= 4e", D1["D_ge_4e"] == 8273, D1["D_ge_4e"])
    chk("D1: all 31,432 have D >= e", D1["D_ge_e"] == 31432)
    chk("C1: 18 cells, rho == 1 on 18", fc["C1"]["cells"] == 18
        and fc["C1"]["rho1"] == 18 and fc["C1"]["bad"] == [])
    ex = load("deskM_extra.json")
    chk("X3: 15 cells (n=9,10) with lambda_a=1/3, lambda_b=2/3, Qa good, Qb bad",
        ex["X3"]["cells"] == 15 and ex["X3"]["lam_a_third"] == 15
        and ex["X3"]["lam_b_two_thirds"] == 15 and ex["X3"]["qa_good"] == 15
        and ex["X3"]["qb_good"] == 0 and ex["X3"]["bad"] == [])

    # ---------------------------------------------------------------- §3
    S2 = fc["S2"]
    chk("S2: 461 sum-rule checks 0 bad", S2["checked"] == 461 and S2["bad"] == [],
        S2["checked"])
    X4 = ex["X4"]
    chk("X4: 31,432 cases, 0 all-high", X4["cases"] == 31432 and X4["all_high"] == 0,
        (X4["cases"], X4["all_high"]))
    chk("X4: 4,383 all-low / 27,049 mixed",
        X4["all_low"] == 4383 and X4["mixed"] == 27049, (X4["all_low"], X4["mixed"]))
    sm = load("deskM_sum.json")
    chk("S2b: 31,441 sum-rule checks, 0 bad",
        sm["checked"] == 31441 and sm["bad_e"] == [] and sm["bad_D"] == []
        and sm["bad_sum"] == [], sm["checked"])
    chk("S2b: DP-vs-brute-force 79 checks 0 bad", sm["xcheck"] == 79
        and sm["xbad"] == [], sm["xcheck"])
    chk("S2b: 9 n=10 cells all rho == 1", sm["cells_n10"] == 9
        and sm["cells_n10_rho1"] == 9, sm["cells_n10_rho1"])
    B2 = fc["B2"]
    chk("B2: 105 |U|=2 cases, 83 all-low, 22 mixed, 0 interior-free",
        B2["cases"] == 105 and B2["all_low"] == 83 and B2["mixed"] == 22
        and B2["ifree"] == 0, (B2["cases"], B2["all_low"], B2["mixed"]))

    # ---------------------------------------------------------------- §4
    TW = fc["TW"]
    chk("TW: 19,448 posets, 18,901 twin pairs, 0 bad",
        TW["posets"] == 19448 and TW["twin_pairs"] == 18901 and TW["bad"] == [],
        (TW["posets"], TW["twin_pairs"]))
    chk("TW: 0 interior-free posets with twins", TW["ifree_with_twins"] == [])
    X5 = ex["X5"]
    chk("X5: 13,116 twin pairs in U, 0 bad, 10,225 cases",
        X5["twin_pairs"] == 13116 and X5["bad"] == []
        and X5["cases_with_twins"] == 10225,
        (X5["twin_pairs"], X5["cases_with_twins"]))

    # ---------------------------------------------------------------- §5
    U2 = fc["U2"]
    chk("U2: 31,026 orientations, 0 interior-free", U2["total"] == 31026
        and U2["ifree_any"] == 0)
    chk("U2: I_a = empty 2,449 (M-X class)", U2["Ia_empty"] == 2449, U2["Ia_empty"])
    chk("U2: twins 10,225", U2["twins"] == 10225, U2["twins"])
    A2 = fc["A2"]
    chk("A2: 5,336 A-non-empty orientations, 0 interior-free",
        A2["total"] == 5336 and A2["ifree_any"] == 0)
    chk("A2: |A| = 1 in 5,210; |B| = 1 in 0", A2["A_one"] == 5210
        and A2["B_one"] == 0, (A2["A_one"], A2["B_one"]))

    # ---------------------------------------------------------------- §7 cell count = c(n-3)
    c = [0] * 12
    c[0] = c[1] = c[2] = 1
    for k in range(3, 12):
        c[k] = c[k - 1] + c[k - 3]
    per_n = {int(k): v for k, v in fc["C1"]["per_n"].items()}
    per_n[10] = len(s10["cells"])
    chk("cells per n = c(n-3) for n=3..10",
        all(per_n.get(n, 0) == c[n - 3] for n in range(3, 11)),
        {n: (per_n.get(n), c[n - 3]) for n in range(3, 11)})

    # ---------------------------------------------------------------- §8
    X2 = ex["X2"]
    chk("X2: 185 block chains, 244 maximal deletions",
        X2["posets"] == 185 and X2["deletions"] == 244,
        (X2["posets"], X2["deletions"]))
    chk("X2: 59 low-lambda (<=1/3), 0 bad", X2["low"] == 59 and X2["low_bad"] == []
        and X2["good_low"] == 59, (X2["low"], len(X2["low_bad"])))

    # ---------------------------------------------------------------- §9
    X1 = ex["X1"]
    chk("X1: 23,587 |B|=1, A!=empty orientations", X1["cases"] == 23587, X1["cases"])
    chk("X1: 5,976 distinct p(a,b) values", len(X1["pab"]) == 5976, len(X1["pab"]))
    chk("X1: max p(a,b) = 13/21", X1["max_pab"] == "13/21", X1["max_pab"])
    vals = sorted(Fraction(k) for k in X1["pab"])
    chk("X1: min p(a,b) = 2/9", vals[0] == Fraction(2, 9), vals[0])
    chk("X1: no value >= 2/3", all(v < Fraction(2, 3) for v in vals))
    chk("X1: 5,210 values <= 1/3",
        sum(X1["pab"][str(v)] for v in vals if v <= Fraction(1, 3)) == 5210,
        sum(X1["pab"][str(v)] for v in vals if v <= Fraction(1, 3)))
    chk("X1: 18,377 orientations with (a,b) interior",
        23587 - 5210 == 18377)
    chk("probe: law_pau refuted 69,438 / 76,720",
        pr["law_pau"]["bad_n"] == 69438 and pr["law_pau"]["checked"] == 76720,
        (pr["law_pau"]["bad_n"], pr["law_pau"]["checked"]))

    # ---------------------------------------------------------------- §5.1'/§9.4 coverage
    cv = load("deskM_cover.json")
    cA = cv["brickA"]
    chk("COV A: 5,336 orientations, 528 with C=empty, 4,808 residual",
        cA["total"] == 5336 and cA["C_empty"] == 528 and cA["covered"] == 528
        and cA["rest"] == 4808, (cA["total"], cA["C_empty"], cA["rest"]))
    chk("COV A: twins in A = 63", cA["twinsA"] == 63, cA["twinsA"])
    cU = cv["brickU2"]
    chk("COV U2: 31,026 orientations, covered 11,707, residual 19,319",
        cU["total"] == 31026 and cU["covered"] == 11707 and cU["rest"] == 19319,
        (cU["total"], cU["covered"], cU["rest"]))
    chk("COV U2: I_a=empty 2,449 / twins 10,225 / series 929 / R_bc 152",
        cU["Ia_empty"] == 2449 and cU["twinsU"] == 10225 and cU["series"] == 929
        and cU["R_bc"] == 152, (cU["Ia_empty"], cU["twinsU"], cU["series"], cU["R_bc"]))
    chk("COV U2: R interior-free 152, all block chains",
        cU["R_ifree"] == 152 and cU["R_ifree_nobc"] == 0,
        (cU["R_ifree"], cU["R_ifree_nobc"]))
    chk("COV: residuals concentrated at n=9 (4,453 / 17,516)",
        cA["rest_by_n"].get("9") == 4453 and cU["rest_by_n"].get("9") == 17516,
        (cA["rest_by_n"].get("9"), cU["rest_by_n"].get("9")))

    # ---------------------------------------------------------------- §9.5 M-SIB-X
    sb = load("deskM_sib.json")
    chk("Y1: sibling law 5,753 instances, 0 bad", sb["tested"] == 5753
        and sb["bad"] == [], sb["tested"])
    chk("Y2: sibling inequality 0 violations", sb["bound_bad"] == [])
    chk("Y3: p=1/3 in 405, all with D=e; all 405 D=e-with-sibling at 1/3",
        sb["p_eq_third"] == 405 and sb["p_eq_third_with_D_eq_e"] == 405
        and sb["Deq_e_sib"] == 405,
        (sb["p_eq_third"], sb["p_eq_third_with_D_eq_e"], sb["Deq_e_sib"]))
    chk("Y4: 959 sibling values, min 1/3 max 4/9, none at 1/2 or >= 2/3",
        sb["pvals_n"] == 959
        and min(Fraction(k) for k in sb["pvals"]) == Fraction(1, 3)
        and max(Fraction(k) for k in sb["pvals"]) == Fraction(4, 9)
        and "1/2" not in sb["pvals"]
        and all(Fraction(k) < Fraction(2, 3) for k in sb["pvals"]))
    chk("Y5: all-sibling |U|=2,3,4 -> 88,25,9 (M-SIB-ALL 122)",
        sb["allsib"].get("2") == 88 and sb["allsib"].get("3") == 25
        and sb["allsib"].get("4") == 9 and 88 + 25 + 9 == 122,
        (sb["allsib"].get("2"), sb["allsib"].get("3"), sb["allsib"].get("4")))

    # ---------------------------------------------------------------- §9.5 X6 legacy
    X6 = ex["X6"]
    pv = {k: v for k, v in X6["pvals"].items()}
    vals6 = sorted(Fraction(k) for k in pv)
    chk("X6: 5,754 sibling instances", X6["instances"] == 5754, X6["instances"])
    chk("X6: 959 distinct values, min 1/3, max 4/9",
        len(vals6) == 959 and vals6[0] == Fraction(1, 3) and vals6[-1] == Fraction(4, 9),
        (len(vals6), str(vals6[0]), str(vals6[-1])))
    chk("X6: 406 at 1/3, 406 at 4/9", pv.get("1/3") == 406 and pv.get("4/9") == 406,
        (pv.get("1/3"), pv.get("4/9")))
    chk("X6: no value 1/2 and none >= 2/3",
        Fraction(1, 2) not in vals6 and all(v < Fraction(2, 3) for v in vals6))
    chk("X6: 5,348 interior (5,754 - 406)", 5754 - 406 == 5348)

    # the 6 deskL F3 witnesses all have |B| >= 2
    f3 = json.load(open(HERE.parent / "theattempt-1204e" / "deskL_faces.json"))["F3"]
    chk("F3: 6 witnesses with p=2/3 and A!=empty", f3["disagree"] == 6)
    chk("F3: every witness has |B| = |U| >= 2",
        all(bin(int(w["U"], 2)).count("1") >= 2 for w in f3["witness"]),
        [bin(int(w["U"], 2)).count("1") for w in f3["witness"]])

    print()
    if FAILS:
        print("FAILED:", FAILS)
        sys.exit(1)
    print("ALL RECEIPT CHECKS PASS")


if __name__ == "__main__":
    main()

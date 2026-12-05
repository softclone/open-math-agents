#!/usr/bin/env python3
"""deskF_gapx.py -- new GAP-X subcase proofs, verified (deskF, 2026-12-04).

GAP-X (desk1): Q,R block chains, |Q|,|R|>=2, >=1 B3 => Q(+)R has an interior
pair.  desk1 proved the chain+chain case (Lemma 4.5) and left the mixed case.
Here we verify two NEW unconditional pieces:

  Lemma 4.5 reference (chain+chain): chain_q (+) chain_r has an interior pair
      unless {q,r}=={1,2}, via the clean h_i=(q)_i/(q+r)_i probe in EITHER
      direction (both factors are chains, so both rank-1 probes are clean).
      NOTE: for chain_q (+) general BC_R only the q>r/2 subcase follows from
      the single clean rank-1 probe; the rest is the open GAP-X.

  F-AP straddle witness: for Q,R BC with a B3 block in R, if some x in Q has
      M[x,p_R] <= 1/3 and M[x,q_R] >= 2/3, then M[x,r_R] in (1/3,2/3)
      (arithmetic-progression middle).  Counts how many mixed pairs are
      witnessed this way.

All numbers computed in-code (GP841).
"""
import sys, json
from fractions import Fraction
from math import comb
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204b")
import peel_structure as PS
import deskF_lib as F

OUT = "C:/Users/user/shop4/data/theattempt-1204b/deskF_gapx_results.json"


def h_seq(q, r):
    """h_i = (q)_i/(q+r)_i = p(a_i, c1) for chain_q vs rank-1 element."""
    out = []
    num = den = 1
    for i in range(1, q + 1):
        num *= (q - i + 1)
        den *= (q + r - i + 1)
        out.append(Fraction(num, den))
    return out


def lemma45_interior(q, r):
    """Return an interior h_i value in EITHER direction, or None if {q,r}=={1,2}.
    Both factors are chains here, so both rank-1 probes are clean (Lemma 4.5)."""
    if {q, r} == {1, 2}:
        return None
    for seq in (h_seq(q, r), h_seq(r, q)):
        for i, h in enumerate(seq, 1):
            if Fraction(1, 3) < h < Fraction(2, 3):
                return (i, h)
    return "NO_INTERIOR_FOUND"   # would contradict Lemma 4.5


def main():
    res = {}
    # --- Lemma 4.5 chain+chain reference: formula face, total<=18 ----------
    n_pairs = 0
    bad = []
    exceptions = []
    for q in range(1, 18):
        for r in range(2, 18):
            if q + r > 18:
                continue
            n_pairs += 1
            w = lemma45_interior(q, r)
            if w is None:
                exceptions.append((q, r))
            elif w == "NO_INTERIOR_FOUND":
                bad.append((q, r))
    res["lemma45_chain_chain"] = {
        "pairs_checked": n_pairs, "no_interior_violations": bad,
        "exceptions_{1,2}": exceptions,
        "note": "chain_q (+) chain_r; clean h_i probe in either direction"}

    # --- cross-check vs actual DP for chain_q (+) R, R starts B1, small ----
    dp_checked = 0
    dp_bad = []
    for q in range(1, 6):
        for r in range(2, 7):
            if q + r > 9:
                continue
            for cR in PS.compositions_13(r):
                if cR[0] != 1:
                    continue   # R must start with B1
                cQ = (1,) * q
                dQ = F.L.block_chain(cQ)
                dR = F.L.block_chain(cR)
                d = F.L.disjoint_union(dQ, dR)
                n = len(d)
                f = F.faces(d, n)
                dp_checked += 1
                if {q, r} == {1, 2}:
                    continue
                if len(f["interior"]) == 0:
                    dp_bad.append((cQ, cR))
    res["chain_bcB1start_DP"] = {"pairs_checked": dp_checked,
                                 "violations": dp_bad}

    # --- F-AP straddle witness on mixed BC pairs, total<=12 ---------------
    n_mixed = 0
    n_straddle = 0
    n_interior_any = 0
    straddle_examples = []
    comps = {s: list(PS.compositions_13(s)) for s in range(1, 12)}
    for q in range(2, 11):
        for r in range(2, 11):
            if q + r > 12:
                continue
            for cQ in comps[q]:
                for cR in comps[r]:
                    if 3 not in cQ and 3 not in cR:
                        continue   # need >=1 B3 total
                    n_mixed += 1
                    lQ = F.bc_rank_laws(cQ)
                    lR = F.bc_rank_laws(cR)
                    straddle = False
                    any_interior = False
                    # try each B3 block of R as the AP probe
                    for biR, b in enumerate(cR):
                        if b != 3:
                            continue
                        rows = F.check_AP(cQ, cR, biR)
                        for (name, Mp, Mr, Mq, isAP) in rows:
                            if Fraction(1, 3) < Mr < Fraction(2, 3):
                                any_interior = True
                            if Mp <= Fraction(1, 3) and Mq >= Fraction(2, 3):
                                straddle = True
                    # also symmetric: B3 block of Q probed by R elements
                    for biQ, b in enumerate(cQ):
                        if b != 3:
                            continue
                        rows = F.check_AP(cR, cQ, biQ)
                        for (name, Mp, Mr, Mq, isAP) in rows:
                            if Fraction(1, 3) < Mr < Fraction(2, 3):
                                any_interior = True
                            if Mp <= Fraction(1, 3) and Mq >= Fraction(2, 3):
                                straddle = True
                    if straddle:
                        n_straddle += 1
                        if len(straddle_examples) < 8:
                            straddle_examples.append((cQ, cR))
                    if any_interior:
                        n_interior_any += 1
    res["FAP_straddle"] = {
        "mixed_pairs": n_mixed,
        "pairs_with_straddle_witness": n_straddle,
        "pairs_with_AP_middle_interior": n_interior_any,
        "examples": straddle_examples,
        "note": "straddle => AP-middle interior (unconditional); the rest of "
                "GAP-X is the no-straddle (boundary-between-blocks) case"}
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()

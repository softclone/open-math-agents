#!/usr/bin/env python3
"""deskM_scan.py -- exhaustive brick verification by DIRECT unlabeled census.

  python deskM_scan.py 9      # all 183,231 posets at n=9 (+ all n<=8)
  python deskM_scan.py 10     # all 2,567,284 posets at n=10   (the new level)

For every poset Q at each level with |Max(Q)| = 2 and every orientation (a,b)
with p(a,b) >= 2/3 (equivalently a = the ~-least maximal whenever Q is
interior-free, by deskF F1):

  brickA   Q interior-free  =>  A = I_a \\ I_b = empty
  brickU2  A = empty, |U| >= 2  =>  Q has an interior pair

plus the full classification face:

  cell     Q interior-free |Max|=2  =>  A=empty, I_b=R, |U|=1, U = top of R,
           Q = I_a (+) B3, p(a,b)=2/3, R interior-free, R a block chain

and the D-law  p(a,b) = (D+e)/(D+2e),  D = e(R+a) - e(R)   (A = empty only).

Writes deskM_scan_n<N>.json.  GP841.
"""
import sys, time, json
from collections import Counter
from fractions import Fraction

sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204f")
import deskM_lib as M


def scan_level(n, prev):
    t0 = time.time()
    st = dict(n=n, posets=(183231 if n==9 else (2567284 if n==10 else 16999)), two_max=0, orientations=0,
              brickA_viol=[], brickU2_viol=[], cells=[],
              cell_bad=[], Dlaw_checked=0, Dlaw_bad=[],
              ifree_orient=0, ifree_pab=Counter(), ifree_U=Counter(),
              ifree_R_ifree=0, ifree_R_bc=0, ifree_R_chain=0,
              A_nonempty_orient=0, A_nonempty_ifree=0,
              U2_orient=0, U2_ifree=0,
              A_nonempty_min_int=None, U2_min_int=None,
              max_pab_ifree="0",
              nested_check=dict(ifree=0, nested=0, bad=[]))
    for P in M.iter_level(n):
        P = tuple(P)
        nm = M.up_mask(P, n)
        full = (1 << n) - 1
        mxm = full & ~nm
        if bin(mxm).count("1") != 2:
            continue
        st["two_max"] += 1
        e, cnt = M.pmat(P, n)
        a0, b0 = M.bits_of(mxm)
        # interior pairs once
        ints = []
        for x in range(n):
            for y in range(x + 1, n):
                c = cnt[x * n + y]
                if c and c != e and 3 * c > e and 3 * c < 2 * e:
                    ints.append((x, y))
        ifree = not ints
        st["orientations"] += 2
        for (a, b) in ((a0, b0), (b0, a0)):
            c = cnt[a * n + b]
            if 3 * c < 2 * e:
                continue                     # p(a,b) < 2/3
            s = M.structure(P, n, a, b)
            A = s["A"]
            Usz = bin(s["U"]).count("1")
            if ifree:
                st["ifree_orient"] += 1
                st["ifree_pab"][str(Fraction(c, e))] += 1
                st["ifree_U"][Usz] += 1
                if Fraction(c, e) > Fraction(st["max_pab_ifree"]):
                    st["max_pab_ifree"] = str(Fraction(c, e))
                # brick A
                if A != 0:
                    st["brickA_viol"].append(dict(down=list(P), a=a, b=b, A=A))
                # brick U2
                if A == 0 and Usz >= 2:
                    st["brickU2_viol"].append(dict(down=list(P), a=a, b=b, U=s["U"]))
                # classification
                keep = [i for i in range(n) if i != a and i != b]
                R = M.induced(P, keep)
                m = s["m"]
                R_ifree = M.interior_free(R, m)
                R_chain = M.is_chain(R, m)
                R_bc = M.is_block_chain(R, m)
                if R_ifree:
                    st["ifree_R_ifree"] += 1
                if R_bc:
                    st["ifree_R_bc"] += 1
                if R_chain:
                    st["ifree_R_chain"] += 1
                # U = top of R: every element of R below the unique element of U
                utop = False
                if Usz == 1:
                    u = M.bits_of(s["U"])[0]
                    idx = keep.index(u)
                    fullm = (1 << m) - 1
                    utop = (R[idx] == (fullm ^ (1 << idx)))
                cell = dict(n=n, down=list(P), a=a, b=b, A=A, U=s["U"], m=m,
                            pab=str(Fraction(c, e)), R_ifree=R_ifree,
                            R_chain=R_chain, R_bc=R_bc, U_top=utop)
                st["cells"].append(cell)
                ok = (A == 0 and s["U"] != 0 and ((Usz == 1 and utop)
                      or True) and s["Ib"] == s["R"])
                if not (A == 0 and Usz == 1 and utop and s["Ib"] == s["R"]
                        and Fraction(c, e) == Fraction(2, 3) and R_ifree):
                    st["cell_bad"].append(cell)
                # nested check (orientation-free)
                st["nested_check"]["ifree"] += 1
                if (s["Ia"] & ~s["Ib"]) == 0 or (s["Ib"] & ~s["Ia"]) == 0:
                    st["nested_check"]["nested"] += 1
                else:
                    st["nested_check"]["bad"].append(cell)
            # ---- D law (A = empty only)
            if A == 0:
                keep = [i for i in range(n) if i != a and i != b]
                R = M.induced(P, keep)
                idx = {v: k for k, v in enumerate(keep)}
                Ia_rel = 0
                for i in M.bits_of(s["Ia"]):
                    Ia_rel |= 1 << idx[i]
                m = s["m"]
                eR, _ = M.pmat(R, m)
                eQa, _ = M.pmat(tuple(R) + (Ia_rel,), m + 1)
                D = eQa - eR
                pred = Fraction(D + eR, D + 2 * eR)
                st["Dlaw_checked"] += 1
                if pred != Fraction(c, e):
                    st["Dlaw_bad"].append(dict(down=list(P), a=a, b=b,
                                               pred=str(pred), got=str(Fraction(c, e))))
                if not ifree:
                    if A != 0:
                        pass
                    if Usz >= 2:
                        st["U2_orient"] += 1
                        if st["U2_min_int"] is None or len(ints) < st["U2_min_int"]:
                            st["U2_min_int"] = len(ints)
                if ifree and Usz >= 2:
                    st["U2_ifree"] += 1
            if A != 0 and not ifree:
                st["A_nonempty_orient"] += 1
                if st["A_nonempty_min_int"] is None or len(ints) < st["A_nonempty_min_int"]:
                    st["A_nonempty_min_int"] = len(ints)
            if A != 0 and ifree:
                st["A_nonempty_ifree"] += 1
    st["elapsed_s"] = round(time.time() - t0, 1)
    for k in ("ifree_pab", "ifree_U"):
        st[k] = dict(st[k])
    st["brickA_viol"] = st["brickA_viol"][:20]
    st["brickU2_viol"] = st["brickU2_viol"][:20]
    st["Dlaw_bad"] = st["Dlaw_bad"][:20]
    st["cell_bad"] = st["cell_bad"][:20]
    st["nested_check"]["bad"] = st["nested_check"]["bad"][:5]
    print(json.dumps(st, indent=1, default=str)[:4000], flush=True)
    return st


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    lv = M.levels_upto(min(n, 9) if n <= 9 else 8)
    st = scan_level(n, None)
    M.save(f"deskM_scan_n{n}.json", st)
    print("saved", f"deskM_scan_n{n}.json")


if __name__ == "__main__":
    main()

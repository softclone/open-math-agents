"""Independent verification faces for T1 (tight-poset classification).
All numbers computed here (GP841).  Cross-checks shop DP vs from-scratch
permutation brute force, and recognizer vs constructor.
Run: C:/Python313/python.exe verify_T1.py
"""
import sys, os, json, itertools
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as ID
import peel_memo as PM
import peel_structure as PS
from desk1_lib import (chain, ordinal_sum, disjoint_union, B1, B3, block_chain,
                   recognize_blocks, dp_faces, faces_from_cnt, width)

OUT = os.path.dirname(os.path.abspath(__file__))

def brute_pair_counts(down, n):
    cnt = [0]*(n*n); total = 0
    for perm in itertools.permutations(range(n)):
        pos = [0]*n
        for k, v in enumerate(perm): pos[v] = k
        ok = True
        for i in range(n):
            d = down[i]
            while d:
                b = d & -d; j = b.bit_length()-1; d ^= b
                if pos[j] > pos[i]: ok = False; break
            if not ok: break
        if not ok: continue
        total += 1
        for a in range(n):
            for b in range(a+1, n):
                if pos[a] < pos[b]: cnt[a*n+b] += 1
                else: cnt[b*n+a] += 1
    return total, cnt

def main():
    report = {}
    # 0. recognizer vs constructor cross-check (compositions n<=10)
    rec_bad = 0; rec_checked = 0
    for n in range(1, 11):
        for comp in PS.compositions_13(n):
            P = PS.block_poset(comp)          # shop constructor
            mine = block_chain(comp)
            rb = recognize_blocks(P)
            rec_checked += 1
            if rb is None or tuple(rb) != comp or recognize_blocks(mine) is None:
                rec_bad += 1
                print("REC BAD comp=%s shop=%s rb=%s" % (comp, P, rb))
    for n in range(1, 9):
        rb = recognize_blocks(chain(n))
        if rb != [1]*n: rec_bad += 1; print("chain rec bad", n, rb)
    report["recognizer"] = dict(checked=rec_checked, bad=rec_bad)
    print("Recognizer vs constructor: checked=%d bad=%d" % (rec_checked, rec_bad))

    # 1. DP vs brute force, all unlabeled n<=6
    mismatch = 0; checked = 0
    for n in range(1, 7):
        for cf, down in PM.gen_unlabeled(n).items():
            bt, bc = brute_pair_counts(down, n)
            f = ID.ideal_face2(down, n)
            checked += 1
            if bt != f["total"] or bc != f["cnt"]:
                mismatch += 1
                if mismatch <= 3: print("MISMATCH n=%d down=%s" % (n, down))
    report["dp_vs_brute"] = dict(checked=checked, mismatch=mismatch)
    print("DP vs brute force: checked=%d mismatch=%d" % (checked, mismatch))

    # 2. full unlabeled census n=1..8 : T1 and (star)
    A000112 = {1:1,2:2,3:5,4:16,5:63,6:318,7:2045,8:16999}
    census = {}; tight_by_n = {}
    for n in range(1, 9):
        unl = PM.gen_unlabeled(n)
        n_tight=n_block=n_interiorfree=0; t1_bad=[]; star_bad=[]
        widths_tight=set(); best=None; tight_reps=[]
        for cf, down in unl.items():
            f = dp_faces(down, n)
            rb = recognize_blocks(down)
            bc = (rb is not None) and (3 in rb)
            tight = f["tight"]
            if tight: n_tight += 1; tight_reps.append(down)
            if bc: n_block += 1
            if not f["interior"]: n_interiorfree += 1
            if tight != bc: t1_bad.append(down)
            if (not f["interior"]) and (rb is None): star_bad.append(down)
            if tight: widths_tight.add(width(down, n))
            if (rb is None) and (best is None or f["delta"] < best[0]):
                best = (f["delta"], down)
        census[n] = dict(posets=len(unl), A000112=A000112[n],
                         count_ok=(len(unl)==A000112[n]), tight=n_tight,
                         block=n_block, interiorfree=n_interiorfree,
                         T1_violations=len(t1_bad), star_violations=len(star_bad),
                         tight_widths=sorted(widths_tight),
                         min_delta_nonblock=str(best[0]) if best else None,
                         tight_reps=tight_reps)
        tight_by_n[n] = n_tight
        print("n=%d posets=%d ok=%s tight=%d block=%d interiorfree=%d T1bad=%d "
              "starbad=%d tightwidths=%s min_delta_nonblock=%s" % (
              n, len(unl), len(unl)==A000112[n], n_tight, n_block, n_interiorfree,
              len(t1_bad), len(star_bad), sorted(widths_tight),
              best[0] if best else None))
    report["census"] = census; report["tight_by_n"] = tight_by_n
    with open(os.path.join(OUT, "desk1_census.json"), "w") as fh:
        json.dump(report, fh, indent=2, default=str)
    print("WROTE desk1_census.json")

if __name__ == "__main__":
    main()

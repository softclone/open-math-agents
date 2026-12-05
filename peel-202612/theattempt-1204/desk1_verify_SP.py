"""Second verification face: series-parallel classification, parallel-block
lemma (Lemma X), composition-inheritance, and exact-fraction examples.
Run: C:/Python313/python.exe verify_SP.py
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

def all_block_chains(k):
    """all ordinal sums of B1/B3 with total size k (compositions of k into 1,3)."""
    if k == 0:
        yield ()
        return
    for first in (1, 3):
        if first <= k:
            for rest in all_block_chains(k-first):
                yield (first,) + rest

def build_bc(comp):
    d = ()
    for b in comp:
        d = ordinal_sum(d, B1 if b == 1 else B3)
    return d

def main():
    rep = {}
    # ---- SP census by series/parallel closure, n=1..9 ----
    SP = {1: {PM.canonical(chain(1), 1): chain(1)}}
    sp_rows = {}
    for n in range(2, 10):
        cur = {}
        for a in range(1, n):
            b = n-a
            for Q in SP[a].values():
                for R in SP[b].values():
                    for child in (ordinal_sum(Q, R), disjoint_union(Q, R)):
                        cf = PM.canonical(child, n)
                        if cf not in cur:
                            cur[cf] = child
        SP[n] = cur
        n_tight = n_block = n_interiorfree = t1bad = starbad = 0
        for cf, down in cur.items():
            f = dp_faces(down, n)
            rb = recognize_blocks(down)
            bc = (rb is not None) and (3 in rb)
            if f["tight"]: n_tight += 1
            if bc: n_block += 1
            if not f["interior"]: n_interiorfree += 1
            if f["tight"] != bc: t1bad += 1
            if (not f["interior"]) and (rb is None): starbad += 1
        sp_rows[n] = dict(sp_posets=len(cur), tight=n_tight, block=n_block,
                          interiorfree=n_interiorfree, T1bad=t1bad, starbad=starbad)
        print("SP n=%d count=%d tight=%d block=%d interiorfree=%d T1bad=%d starbad=%d"
              % (n, len(cur), n_tight, n_block, n_interiorfree, t1bad, starbad))
    rep["sp_census"] = sp_rows

    # ---- Lemma X: block-chain parallel pairs, total size <= 12 ----
    BC = {k: [build_bc(c) for c in all_block_chains(k)] for k in range(1, 12)}
    lx_checked = 0; lx_bad = []; mixed_witness = {}
    for q in range(1, 12):
        for r in range(1, 12-q+1):
            for Q in BC[q]:
                for R in BC[r]:
                    P = disjoint_union(Q, R)
                    f = dp_faces(P, q+r)
                    lx_checked += 1
                    allowed = (q, r) in ((2,1),(1,2))
                    interiorfree = (not f["interior"])
                    if interiorfree != allowed:
                        lx_bad.append((q, r, Q, R, interiorfree, allowed))
                    # record a witness interior pair for mixed cases
                    if f["interior"] and (q>=3 or r>=3):
                        key = (q, r)
                        if key not in mixed_witness:
                            mixed_witness[key] = str(f["interior"][0])
    rep["lemmaX"] = dict(pairs_checked=lx_checked, violations=len(lx_bad),
                         bad=lx_bad[:10])
    print("Lemma X: pairs_checked=%d violations=%d" % (lx_checked, len(lx_bad)))

    # ---- composition inheritance: within-factor probabilities preserved ----
    inh_bad = 0; inh_checked = 0
    import random
    rng = random.Random(1204)
    for n in range(2, 7):
        unl = list(PM.gen_unlabeled(n).values())
        for _ in range(40):
            Q = rng.choice(unl); R = rng.choice(unl)
            a, b = len(Q), len(R)
            for P, embed in ((ordinal_sum(Q,R), ("series",)),
                             (disjoint_union(Q,R), ("parallel",))):
                fP = ID.ideal_face2(P, a+b)
                fQ = ID.ideal_face2(Q, a)
                fR = ID.ideal_face2(R, b)
                tP, tQ, tR = fP["total"], fQ["total"], fR["total"]
                # within Q: pairs x<y in Q
                for x in range(a):
                    for y in range(x+1, a):
                        cQ = fQ["cnt"][x*a+y]
                        if cQ in (0, tQ): continue
                        cP = fP["cnt"][x*(a+b)+y]
                        inh_checked += 1
                        if Fraction(cQ, tQ) != Fraction(cP, tP):
                            inh_bad += 1
                # within R (shifted by a)
                for x in range(b):
                    for y in range(x+1, b):
                        cR = fR["cnt"][x*b+y]
                        if cR in (0, tR): continue
                        cP = fP["cnt"][(a+x)*(a+b)+(a+y)]
                        inh_checked += 1
                        if Fraction(cR, tR) != Fraction(cP, tP):
                            inh_bad += 1
    rep["inheritance"] = dict(checked=inh_checked, bad=inh_bad)
    print("Inheritance (series+parallel within-factor): checked=%d bad=%d"
          % (inh_checked, inh_bad))

    # ---- exact-fraction examples ----
    def show(name, down):
        n = len(down)
        f = dp_faces(down, n)
        # also ideal-based count for the definitional counterexample
        return dict(name=name, n=n, total=f["total"],
                    fair=[(x,y,str(p)) for x,y,p in f["fair"]],
                    interior=[(x,y,str(p)) for x,y,p in f["interior"]],
                    delta=str(f["delta"]), tight=f["tight"],
                    width=width(down,n))
    N = (0, 0, 1<<0, (1<<1)|(1<<2))   # a<b, c<b, c<d  (indices 0=a,1=b,2=c,3=d)
    # build N carefully: elements 0,1,2,3 ; 0<1, 2<1, 2<3
    N = (0, (1<<0)|(1<<2), 0, (1<<2))
    triangle = (0, 0, (1<<0)|(1<<1))   # a<c, b<c
    S3 = tuple((1<<6)-1 ^ (1<<i) for i in range(6))  # standard example: a_i < b_j iff i!=j
    # S6 proper: bottoms 0,1,2 ; tops 3,4,5 ; bottom i < top j iff i != j-3
    S3 = (0,0,0, 0,0,0)
    d = [0]*6
    for i in range(3):
        for j in range(3):
            if i != j:
                d[3+j] |= (1<<i)
    S3 = tuple(d)
    two_plus_two = disjoint_union(chain(2), chain(2))
    examples = [
        show("B3 = C2 ⊔ C1", B3),
        show("C2 (chain2)", chain(2)),
        show("C3 ⊔ C1", disjoint_union(chain(3), chain(1))),
        show("B3 ⊔ C1", disjoint_union(B3, chain(1))),
        show("N poset", N),
        show("triangle (V dual)", triangle),
        show("S3 standard example", S3),
        show("2+2", two_plus_two),
        show("antichain3", disjoint_union(disjoint_union(B1,B1),B1)),
        show("B3 ⊕ B3", ordinal_sum(B3, B3)),
    ]
    rep["examples"] = examples
    for e in examples:
        print("%-22s n=%d e=%s delta=%s tight=%s width=%d fair=%s interior=%s"
              % (e["name"], e["n"], e["total"], e["delta"], e["tight"], e["width"],
                 e["fair"], e["interior"]))

    # ---- definitional counterexample: ideal-count vs extension-count on C2 ----
    d = chain(2)
    ideals = ID.ideal_lattice(d, 2)[0]
    # ideal-based c for pair (0,1): ideals containing 0 not 1
    c_ideal = sum(1 for I in ideals if (I&1) and not (I&2))
    tot_ideal = len(ideals)
    f = dp_faces(d, 2)
    rep["def_counterexample"] = dict(
        poset="C2", ideal_count_c=c_ideal, ideal_total=tot_ideal,
        ideal_ratio=str(Fraction(c_ideal, tot_ideal)),
        ideal_fair=(tot_ideal <= 3*c_ideal <= 2*tot_ideal),
        extension_total=f["total"], extension_fair=len(f["fair"]),
        extension_tight=f["tight"])
    print("DEF C2: ideal c=%d/%d=%s fair=%s | extension e=%d fair=%d tight=%s"
          % (c_ideal, tot_ideal, Fraction(c_ideal,tot_ideal),
             tot_ideal <= 3*c_ideal <= 2*tot_ideal, f["total"], len(f["fair"]), f["tight"]))

    with open(os.path.join(OUT, "desk1_sp.json"), "w") as fh:
        json.dump(rep, fh, indent=2, default=str)
    print("WROTE desk1_sp.json")

if __name__ == "__main__":
    main()

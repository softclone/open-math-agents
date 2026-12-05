#!/usr/bin/env python3
"""Exploratory: structure of the tight class (all fair pairs on 1/3-2/3 boundary).
Loads census-n56.json tight rows (n=4..7), generates n=3, canonicalizes to
unlabeled classes, computes |Aut|, width, ordinal-sum-of-antichains structure.
GP841: every number printed in-code.
"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as D
import census_n56 as C

DATA = Path("C:/Users/user/shop4/data")

def bits(m):
    out=[]
    while m:
        b=m&-m; m^=b; out.append(b.bit_length()-1)
    return out

def up_masks(down,n):
    up=[0]*n
    for i in range(n):
        for j in bits(down[i]):
            up[j]|=1<<i
    return up

def width_of(down,n):
    # max antichain via Dilworth / brute over subsets for small n
    up=up_masks(down,n)
    inc=[0]*n
    for i in range(n):
        m=0
        for j in range(n):
            if j!=i and not((down[i]>>j)&1) and not((up[i]>>j)&1):
                m|=1<<j
        inc[i]=m
    comp=[down[i]|up[i] for i in range(n)]  # comparable-with mask (excludes i)
    best=0
    for S in range(1<<n):
        ok=True
        for i in bits(S):
            if comp[i]&S:   # some other element of S comparable with i -> not antichain
                ok=False;break
        if ok:
            c=len(bits(S))
            if c>best:best=c
    return best

def is_ordinal_sum_antichains(down,n):
    """True iff poset is a total preorder: comparability is transitive as a
    'layer' relation. Equivalent: the incomparability graph is a disjoint union
    of cliques (each antichain layer), and layers are totally ordered.
    Check: incomparability is an equivalence relation (transitive)."""
    up=up_masks(down,n)
    inc=[0]*n
    for i in range(n):
        m=0
        for j in range(n):
            if j!=i and not((down[i]>>j)&1) and not((up[i]>>j)&1):
                m|=1<<j
        inc[i]=m
    # incomparability transitive?
    for i in range(n):
        for j in bits(inc[i]):
            # inc[j] must equal inc[i] (same clique), and i in inc[j]
            if inc[j]!=inc[i]:
                return False,None
    # build layers = connected components of incomparability (cliques)
    seen=0; layers=[]
    for i in range(n):
        if (seen>>i)&1: continue
        comp=inc[i]|(1<<i)
        layers.append(comp)
        seen|=comp
    # order layers by down-set: layer A < layer B iff any a in A below any b in B
    k=len(layers)
    order=[]
    # each layer's elements have identical down/up outside layer
    reps=[bits(L)[0] for L in layers]
    idx=sorted(range(k), key=lambda t: (bin(down[reps[t]]).count('1')))
    sizes=[len(bits(layers[t])) for t in idx]
    return True, tuple(sizes)

def aut_count(down,n):
    """Count automorphisms by backtracking with invariant pruning."""
    up=up_masks(down,n)
    dinv=[(bin(down[i]).count('1'), bin(up[i]).count('1')) for i in range(n)]
    perm=[-1]*n
    used=[False]*n
    cnt=0
    # order domain by rarest invariant first
    from collections import Counter
    freq=Counter(dinv)
    order=sorted(range(n), key=lambda i: freq[dinv[i]])
    def rec(k):
        nonlocal cnt
        if k==n:
            cnt+=1; return
        i=order[k]
        for j in range(n):
            if used[j]: continue
            if dinv[j]!=dinv[i]: continue
            # consistency with already-mapped elements
            ok=True
            for kk in range(k):
                ii=order[kk]; jj=perm[ii]
                # relation i<->ii must match j<->jj
                a=(down[i]>>ii)&1; b=(down[j]>>jj)&1
                if a!=b: ok=False;break
                a=(down[ii]>>i)&1; b=(down[jj]>>j)&1
                if a!=b: ok=False;break
            if not ok: continue
            perm[i]=j; used[j]=True
            rec(k+1)
            used[j]=False; perm[i]=-1
    rec(0)
    return cnt

def canonical(down,n):
    """Canonical form: min over relabelings of sorted down-mask tuple.
    Uses invariant-pruned search to find the min encoding."""
    best=None
    up=up_masks(down,n)
    dinv=[(bin(down[i]).count('1'), bin(up[i]).count('1')) for i in range(n)]
    from collections import Counter
    freq=Counter(dinv)
    # We search permutations mapping to minimize the sorted relation encoding.
    # Simpler: enumerate all perms for n<=7 but prune via invariant classes.
    # Build target: assign new labels 0..n-1; choose preimage order.
    perm=[-1]*n  # newlabel -> oldlabel
    used=[False]*n
    import itertools
    # group old labels by invariant; canonical must map invariant classes to
    # contiguous new-label blocks sorted by invariant.
    classes=sorted(set(dinv))
    blocks=[]
    for cl in classes:
        blocks.append([i for i in range(n) if dinv[i]==cl])
    bestcode=None
    def enc(perm):
        # relabel: new down masks
        nd=[0]*n
        for newi in range(n):
            oldi=perm[newi]
            for oldj in bits(down[oldi]):
                # find new label of oldj
                nj=perm.index(oldj)
                nd[newi]|=1<<nj
        return tuple(sorted(nd))
    def rec(pos):
        nonlocal bestcode
        if pos==n:
            code=enc(perm)
            if bestcode is None or code<bestcode:
                bestcode=code
            return
        # which block does new label pos belong to?
        # blocks laid out in order
        bi=0; off=pos
        while off>=len(blocks[bi]):
            off-=len(blocks[bi]); bi+=1
        for oldi in blocks[bi]:
            if used[oldi]: continue
            perm[pos]=oldi; used[oldi]=True
            rec(pos+1)
            used[oldi]=False; perm[pos]=-1
    rec(0)
    return bestcode

def main():
    doc=json.load(open(DATA/"census-n56.json"))
    alltight={}
    # n=3 generate
    pos3=C.gen_posets(3)
    t3=[]
    for down in pos3:
        total,cnt=C.analyze(down,3)
        is_total=all((down[y]>>x&1) or (down[x]>>y&1) for x in range(3) for y in range(x+1,3))
        if is_total: continue
        fair=[]; interior=[]
        for x in range(3):
            for y in range(x+1,3):
                c=cnt[x*3+y]
                if 3*c>=total and 3*c<=2*total:
                    fair.append((x,y))
                    if 3*c!=total and 3*c!=2*total: interior.append((x,y))
        if fair and not interior:
            t3.append(list(down))
    alltight[3]=t3
    for n in (4,5,6,7):
        rows=doc["results"][f"n{n}"]["tight_posets"]
        alltight[n]=[r["down"] for r in rows]

    import math
    for n in (3,4,5,6,7):
        downs=alltight[n]
        t0=time.time()
        classes={}  # canonical -> dict(rep, count, aut)
        for down in downs:
            down=tuple(down)
            cf=canonical(down,n)
            if cf not in classes:
                a=aut_count(down,n)
                classes[cf]={"rep":down,"count":0,"aut":a}
            classes[cf]["count"]+=1
        fact=math.factorial(n)
        s=sum(1.0/v["aut"] for v in classes.values())
        print(f"n={n}: labeled_tight={len(downs)} unlabeled_classes={len(classes)} "
              f"tight/n!={len(downs)/fact:.4f} sum(1/|Aut|)={s:.4f} "
              f"classes*? time={time.time()-t0:.1f}s")
        for cf,v in sorted(classes.items(), key=lambda kv:-kv[1]["count"]):
            down=v["rep"]; nn=n
            w=width_of(down,nn)
            osa,sizes=is_ordinal_sum_antichains(down,nn)
            print(f"   class count={v['count']} |Aut|={v['aut']} width={w} "
                  f"ordinal_sum_antichains={osa} layers={sizes} down={list(down)}")
        # verify multiplicity bridge: count == n!/|Aut|
        for cf,v in classes.items():
            assert v["count"]==fact//v["aut"], (n,v["count"],fact,v["aut"])
        print(f"   multiplicity bridge n!/|Aut| verified for all {len(classes)} classes")

if __name__=="__main__":
    main()
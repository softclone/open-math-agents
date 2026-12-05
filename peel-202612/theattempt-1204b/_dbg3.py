import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, interior_pairs, describe, fmt_comp, comps_13, bc_from_comp, bc_size

# role lookup: index of the r-element of each B3 block
def roles_idx(comp):
    blocks, roles = bc_from_comp(comp)
    out={}
    e=0
    for bi,(typ,ids) in enumerate(blocks):
        if typ==3:
            out[bi]=ids[2]   # r
        e+=len(ids)
    return out

# Hypothesis C: both contain B3 -> (r_Q, r_R) interior?
badC=[]; okC=0; totC=0
# Hypothesis B: Q chain, R has B3 -> some x with (x, r_R) interior?
badB=[]; okB=0; totB=0
NMAX=15
for total in range(2,NMAX+1):
    for q in range(1,total):
        r=total-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                if (set((q,r))=={1,2}): continue
                M,_,_=cross_probs(cQ,cR)
                bQ=3 in cQ; bR=3 in cR
                if bQ and bR:
                    totC+=1
                    rq=roles_idx(cQ); rr=roles_idx(cR)
                    # test all pairs of r-elements
                    found=any(Fraction(1,3)<M[a][b]<Fraction(2,3) for a in rq.values() for b in rr.values())
                    if found: okC+=1
                    else: badC.append((cQ,cR))
                elif bR and not bQ:
                    totB+=1
                    rr=roles_idx(cR)
                    found=any(Fraction(1,3)<M[x][b]<Fraction(2,3) for x in range(q) for b in rr.values())
                    if found: okB+=1
                    else: badB.append(("Qchain",cQ,cR))
                elif bQ and not bR:
                    totB+=1
                    rq=roles_idx(cQ)
                    found=any(Fraction(1,3)<M[a][y]<Fraction(2,3) for a in rq.values() for y in range(r))
                    if found: okB+=1
                    else: badB.append(("Rchain",cQ,cR))
print("C (both have B3): pairs=%d  r-pair-works=%d  failures=%d"%(totC,okC,len(badC)))
for b in badC[:8]: print("   C-fail",b)
print("B (one chain): pairs=%d  r-element-works=%d  failures=%d"%(totB,okB,len(badB)))
for b in badB[:12]: print("   B-fail",b)

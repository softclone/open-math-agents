import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, comps_13, bc_from_comp

def windows(comp):
    blocks, roles = bc_from_comp(comp)
    out=[]; prefix=0
    for typ,ids in blocks:
        if typ==1: out.append((prefix+1,prefix+1))
        else:
            p,q,r=ids
            out.append((prefix+1,prefix+2)); out.append((prefix+2,prefix+3)); out.append((prefix+1,prefix+3))
        prefix+=len(ids)
    return out

NMAX=15
hard=[]        # overlapping pairs strictly outside [1/3,2/3]
allbnd=[]      # configs where every overlapping pair is exactly on the boundary
for total in range(2,NMAX+1):
    for q in range(1,total):
        r=total-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                if set((q,r))=={1,2}: continue
                M,_,_=cross_probs(cQ,cR)
                WQ=windows(cQ); WR=windows(cR)
                ovvals=[]
                for x in range(q):
                    lo1,hi1=WQ[x]
                    for y in range(r):
                        lo2,hi2=WR[y]
                        if (lo1/(q+1) < hi2/(r+1)) and (lo2/(r+1) < hi1/(q+1)):
                            p=M[x][y]; ovvals.append(p)
                            if p<Fraction(1,3) or p>Fraction(2,3):
                                hard.append((cQ,cR,x,y,p))
                if ovvals and all(p in (Fraction(1,3),Fraction(2,3)) for p in ovvals):
                    allbnd.append((cQ,cR,len(ovvals)))
print("overlapping pairs strictly outside closed interval: %d"%len(hard))
for h in hard[:10]: print("   ",h)
print("\nconfigs where EVERY overlapping pair sits exactly on {1/3,2/3}: %d"%len(allbnd))
for a in allbnd[:25]: print("   ",a[0],"|",a[1],"  (overlapping pairs: %d)"%a[2])

import sys
from fractions import Fraction
from math import comb
sys.path.insert(0,".")
from gapx_lib import g, g_num, cross_probs, bc_rank_laws, bc_size, describe

def survival_law(compQ, compR, y):
    """P(s_y=k) for y in R, exact, via mixing over y's rank law and beta-binomial."""
    q=bc_size(compQ); r=bc_size(compR)
    lr=bc_rank_laws(compR)[y]
    probs=[Fraction(0)]*(q+1)
    den=comb(q+r,q)
    for j in range(r):
        if lr[j]==0: continue
        w=Fraction(lr[j],3)
        # beta-binomial: P(exactly k Q's before j-th R)
        for k in range(q+1):
            num=comb(j+k,k)*comb(r-j-1+q-k,q-k)
            probs[k]+=w*Fraction(num,den)
    return probs

for q in (20,40):
    cQ=(1,)*q
    for cR in [(1,1,3)]:
        r=bc_size(cR)
        print("=== Q=chain%d R=%s"%(q,"+".join("B1" if b==1 else "B3" for b in cR)))
        for y in range(r):
            law=survival_law(cQ,cR,y)
            S=[]; acc=Fraction(0)
            # S(k)=P(s>=k)
            cum=[Fraction(0)]*(q+2)
            s=Fraction(0)
            for k in range(q,-1,-1):
                s+=law[k]; cum[k]=s
            # cum[k]=P(s>=k)
            vals=[cum[k] for k in range(0,q+1)]
            # crossing: last k with val>2/3
            kstar=max([k for k in range(q+1) if vals[k]>Fraction(2,3)] or [-1])
            print("  y=%s  S(1)=%s  k*=%d S(k*)=%s S(k*+1)=%s atom=%s"%(describe(cR,y),vals[1],kstar,vals[kstar],vals[kstar+1] if kstar+1<=q else None, vals[kstar]-vals[kstar+1] if kstar<q else None))

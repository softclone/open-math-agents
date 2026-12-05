import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, comps_13, bc_rank_laws, bc_size

def mean_ranks(comp):
    """E[rank] of each element as Fraction"""
    q=bc_size(comp); out=[]
    for law in bc_rank_laws(comp):
        s=Fraction(0)
        for i in range(q):
            if law[i]: s+=Fraction(law[i],3)*(i+1)
        out.append(s)
    return out

for TOL in (1,2,3):
    bad=[]; n=0
    NMAX=15
    for total in range(2,NMAX+1):
        for q in range(1,total):
            r=total-q
            for cQ in comps_13(q):
                for cR in comps_13(r):
                    if set((q,r))=={1,2}: continue
                    M,_,_=cross_probs(cQ,cR)
                    mx=mean_ranks(cQ); my=mean_ranks(cR)
                    for x in range(q):
                        for y in range(r):
                            if abs(mx[x]-my[y])<=TOL:
                                n+=1
                                p=M[x][y]
                                if not (Fraction(1,3)<p<Fraction(2,3)):
                                    bad.append((cQ,cR,x,y,p,mx[x],my[y]))
    print("TOL=%d rank units: matched pairs=%d  outside (1/3,2/3): %d"%(TOL,n,len(bad)))
    for b in bad[:6]: print("    ",b)

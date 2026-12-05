import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, comps_13, describe, bc_size, bc_rank_laws

# Q = chain2, R has B3: what is the best witness?
cQ=(1,1)
print("Q=chain2: best interior witness for various R (r<=8)")
for r in range(3,9):
    for cR in comps_13(r):
        if 3 not in cR: continue
        M,q,_=cross_probs(cQ,cR)
        best=None
        for x in range(q):
            for y in range(r):
                p=M[x][y]
                if Fraction(1,3)<p<Fraction(2,3):
                    m=min(p-Fraction(1,3),Fraction(2,3)-p)
                    if best is None or m>best[0]: best=(m,x,y,p)
        print("  R=%-14s best margin=%-10s witness %s vs %s = %s"%(str(cR),best[0],describe(cQ,best[1]),describe(cR,best[2]),best[3]))

import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, comps_13, describe

NMAX=15
bad_y=[]; bad_x=[]; ny=0; nx=0
for total in range(2,NMAX+1):
    for q in range(1,total):
        r=total-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                if set((q,r))=={1,2}: continue
                M,_,_=cross_probs(cQ,cR)
                for y in range(r):
                    ny+=1
                    if not any(Fraction(1,3)<M[x][y]<Fraction(2,3) for x in range(q)): bad_y.append((cQ,cR,y))
                for x in range(q):
                    nx+=1
                    if not any(Fraction(1,3)<M[x][y]<Fraction(2,3) for y in range(r)): bad_x.append((cQ,cR,x))
print("rows(y) with no interior entry: %d / %d"%(len(bad_y),ny))
for b in bad_y[:15]: print("   ",b[0],"|",b[1],"y=",describe(b[1],b[2]))
print("cols(x) with no interior entry: %d / %d"%(len(bad_x),nx))
for b in bad_x[:15]: print("   ",b[0],"|",b[1],"x=",describe(b[0],b[2]))

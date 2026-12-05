import sys
from fractions import Fraction
from math import comb
sys.path.insert(0,".")
from gapx_lib import cross_probs, describe, fmt_comp, comps_13, g

def best_interior(cQ,cR):
    M,q,r=cross_probs(cQ,cR)
    best=None
    for x in range(q):
        for y in range(r):
            p=M[x][y]
            if Fraction(1,3)<p<Fraction(2,3):
                m=min(p-Fraction(1,3),Fraction(2,3)-p)
                if best is None or m<best[0]: best=(m,x,y,p)
    return best,M

for cQ,cR in [((1,)*8,(1,1,3)), ((1,)*8,(1,3)), ((1,)*8,(3,1)), ((1,)*5,(1,1,3)), ((1,)*7,(1,1,3))]:
    b,M=best_interior(cQ,cR)
    print("Q=%s R=%s -> best interior: margin=%s  %s vs %s = %s"%(fmt_comp(cQ),fmt_comp(cR),b[0],describe(cQ,b[1]),describe(cR,b[2]),b[3]))
    print("   as fraction over 3*C(q+r,q):", b[3], " 3p-1 =",3*b[3]-1, " 2-3p =",2-3*b[3], " C(q+r,q)=",comb(sum(cQ)+sum(cR),sum(cQ)))

# print the R=B1+B1+B3, Q=chain8 matrix with margins
M,q,r=cross_probs((1,)*8,(1,1,3))
print("\nQ=chain8 R=B1+B1+B3")
print("        "+"".join("%-26s"%("R:"+describe((1,1,3),y)) for y in range(r)))
for x in range(q):
    row=""
    for y in range(r):
        p=M[x][y]
        tag=""
        if Fraction(1,3)<p<Fraction(2,3): tag="*"
        elif p<=Fraction(1,3): tag="-"
        else: tag="+"
        row+="%-26s"%(str(p)+tag)
    print("%-10s"%describe((1,)*8,x)+row)

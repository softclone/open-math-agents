import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, interior_pairs, describe, fmt_comp, comps_13, g, g_num
from math import comb

def show(cQ,cR):
    M,q,r=cross_probs(cQ,cR)
    print("Q=%s(q=%d) R=%s(r=%d)"%(fmt_comp(cQ),q,fmt_comp(cR),r))
    print("        "+"".join("%-22s"%("R:"+describe(cR,y)) for y in range(r)))
    for x in range(q):
        print("%-8s"%("Q:"+describe(cQ,x))+"".join("%-22s"%str(M[x][y]) for y in range(r)))
    # closest to boundary among all pairs
    best=None
    for x in range(q):
        for y in range(r):
            p=M[x][y]
            m=min(p-Fraction(1,3),Fraction(2,3)-p)
            if best is None or m<best[0]: best=(m,x,y,p)
    m,x,y,p=best
    print("  closest-to-boundary entry: %s vs %s = %s  margin=%s  num=3p-1=%s"%(describe(cQ,x),describe(cR,y),p,m,3*p-1))
    return M

show((1,1,1,1,1,1,1,1),(1,1,3))
print()
show((1,1,1,1,1,1,1,1,1,1,1,1,1), (3,))
print()
# chain_q vs B3 at various positions, q up to 16: min margin
print("chain_q vs single B3: min margin and witness")
for q in range(3,17):
    for cR in [(3,)]:
        M,r_,_=cross_probs((1,)*q,cR)
        best=None
        for x in range(q):
            for y in range(3):
                p=M[x][y]; m=min(p-Fraction(1,3),Fraction(2,3)-p)
                if best is None or m<best[0]: best=(m,x,y,p)
        print("  q=%2d best margin=%-14s witness Q:%s R:%s p=%s"%(q,best[0],describe((1,)*q,best[1]),describe(cR,best[2]),best[3]))

import sys
from fractions import Fraction
from math import comb
sys.path.insert(0,".")

def atom(k,j,q,r):
    """P(exactly j R-elements before the k-th Q element) = P(t_x=j); x at rank k in chain_q."""
    if j<0 or j>r: return Fraction(0)
    # count paths: prefix of k Q's and j R's ending with Q, then rest free
    return Fraction(comb(k-1+j,j)*comb(q-k+r-j, q-k), comb(q+r,q))

worst=[]
for q in range(1,41):
    for r in range(1,41):
        mx=None
        for k in range(1,q+1):
            for j in range(0,r+1):
                a=atom(k,j,q,r)
                if mx is None or a>mx[0]: mx=(a,k,j)
        worst.append((mx[0],q,r,mx[1],mx[2]))
worst.sort(reverse=True)
print("largest slot-atoms (P(t_x=j)) over q,r<=40:")
seen=set()
for w in worst[:15]:
    print("   atom=%-10s q=%2d r=%2d (k=%d,j=%d)"%(w[0],w[1],w[2],w[3],w[4]))
# where does atom exceed 1/3?
over=[w for w in worst if w[0]>Fraction(1,3)]
print("\n(q,r) pairs where some atom > 1/3: %d"%len(over))
print("   examples:",[(w[1],w[2],str(w[0])) for w in over[:12]])
# for fixed q, how does max atom behave as r grows?
for q in (1,2,3,4,5,6,8,10,15,20):
    row=[]
    for r in (1,2,3,4,6,10,20,40):
        mx=max(atom(k,j,q,r) for k in range(1,q+1) for j in range(r+1))
        row.append("r=%d:%.3f"%(r,float(mx)))
    print(" q=%2d  "%q+" ".join(row))

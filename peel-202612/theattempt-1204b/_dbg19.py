import sys
from fractions import Fraction
from math import comb
sys.path.insert(0,".")
from gapx_lib import cross_probs, comps_13, bc_rank_laws, bc_size, bc_from_comp, describe

def middle_elem(comp):
    """element whose rank-window contains ceil((r+1)/2)"""
    r=bc_size(comp); target=(r+1)//2
    blocks,roles=bc_from_comp(comp); prefix=0
    for typ,ids in blocks:
        if typ==1:
            if prefix+1==target: return ids[0]
        else:
            if prefix+1<=target<=prefix+3: return ids[2]   # r element (window covers all 3)
        prefix+=len(ids)
    return None

cQ=(1,1)
bad=[]; tot=0; margins=[]
for r in range(2,26):
    for cR in comps_13(r):
        M,_,_=cross_probs(cQ,cR)
        y=middle_elem(cR)
        p=M[0][y]      # x = a (bottom of Q)
        tot+=1
        if not (Fraction(1,3)<p<Fraction(2,3)):
            bad.append((cR,y,p))
        else:
            margins.append(min(p-Fraction(1,3),Fraction(2,3)-p))
print("Q=chain2, witness (a, middle element of R): configs=%d outside=%d"%(tot,len(bad)))
for b in bad[:10]: print("   ",b)
if margins:
    print("margins: min=%s max=%s"%(min(margins),max(margins)))
# also check x=b
bad2=[]; tot2=0
for r in range(2,26):
    for cR in comps_13(r):
        M,_,_=cross_probs(cQ,cR)
        y=middle_elem(cR)
        p=M[1][y]; tot2+=1
        if not (Fraction(1,3)<p<Fraction(2,3)): bad2.append((cR,y,p))
print("Q=chain2, witness (b, middle element): configs=%d outside=%d"%(tot2,len(bad2)))
for b in bad2[:6]: print("   ",b)

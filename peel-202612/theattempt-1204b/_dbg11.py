import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, comps_13, bc_from_comp, bc_size

def windows(comp):
    """for each element: (lo_rank, hi_rank) support interval of its rank law"""
    blocks, roles = bc_from_comp(comp)
    out=[]; prefix=0
    for typ,ids in blocks:
        if typ==1:
            out.append((prefix+1,prefix+1))
        else:
            p,q,r=ids
            out.append((prefix+1,prefix+2))   # p: ranks 1,2
            out.append((prefix+2,prefix+3))   # q: ranks 2,3
            out.append((prefix+1,prefix+3))   # r: ranks 1,2,3
        prefix+=len(ids)
    return out

NMAX=15
both_overlap_out=[]; left_out=[]; right_out=[]; n1=n2=n3=0
for total in range(2,NMAX+1):
    for q in range(1,total):
        r=total-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                if set((q,r))=={1,2}: continue
                M,_,_=cross_probs(cQ,cR)
                WQ=windows(cQ); WR=windows(cR)
                for x in range(q):
                    lo1,hi1=WQ[x]
                    for y in range(r):
                        lo2,hi2=WR[y]
                        p=M[x][y]
                        ov = (lo1/(q+1) < hi2/(r+1)) and (lo2/(r+1) < hi1/(q+1))
                        left = hi1/(q+1) < lo2/(r+1)
                        right= lo1/(q+1) > hi2/(r+1)
                        if ov:
                            n1+=1
                            if not (Fraction(1,3)<p<Fraction(2,3)): both_overlap_out.append((cQ,cR,x,y,p,lo1,hi1,lo2,hi2))
                        if left:
                            n2+=1
                            if not (p>Fraction(1,3)): left_out.append((cQ,cR,x,y,p))
                        if right:
                            n3+=1
                            if not (p<Fraction(2,3)): right_out.append((cQ,cR,x,y,p))
print("overlapping windows: pairs=%d, outside (1/3,2/3): %d"%(n1,len(both_overlap_out)))
for b in both_overlap_out[:8]: print("   ",b)
print("left-separated windows: pairs=%d, violating (p<=1/3): %d"%(n2,len(left_out)))
for b in left_out[:5]: print("   ",b)
print("right-separated windows: pairs=%d, violating (p>=2/3): %d"%(n3,len(right_out)))
for b in right_out[:5]: print("   ",b)
